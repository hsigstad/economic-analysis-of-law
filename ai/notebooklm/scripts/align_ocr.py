#!/usr/bin/env python3
"""
Align transcript segments to slides using a Panopto Smart-OCR table of contents.

Panopto exposes, for each on-screen change during a recording, a
`{Time (seconds), Caption (OCR'd slide title)}` entry. Saved as a JSON array
of `{"t": <int seconds>, "cap": "<ocr text>", "toc": true}` next to the
transcript, this gives near-exact slide-boundary timestamps — far more reliable
than keyword/temporal/LLM guessing.

Caveats handled here:
- OCR drops Norwegian diacritics (ø->o, å->a, æ->ae) and cases inconsistently,
  so title matching is done on a normalized, diacritic-folded form via difflib.
- Some captions are blank (untitled slides: equations, images, polls) — skipped
  as anchors (they simply don't move the boundary).
- Some captions are stream boilerplate ("the stream will start soon", "the
  stream will resume shortly") — skipped.

This module is course-agnostic (stdlib only: json, re, unicodedata, difflib).
It matches OCR captions against slide titles, builds time->slide anchors, and
turns them into a per-segment slide-number list. If too few captions match the
deck (fewer than 3 anchors), it returns None so the caller can fall back to the
existing keyword/temporal/LLM aligner.

Public API:
- load_ocr_toc(path) -> list[dict]
- _norm(s) -> str
- ocr_anchors(slides, ocr_toc, min_ratio=0.6) -> list[tuple[int, int]]
- align_by_ocr(segments, slides, ocr_toc, min_ratio=0.6) -> list[int] | None

`segments` are objects exposing a start time in seconds (either `.start_seconds`
directly, as parse_transcript.Segment does, or via `.original.start_seconds`, as
clean_transcript.CleanedSegment does). `slides` are objects with `.number` and
`.title`.
"""

import json
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path


# Captions that are stream chrome, not slide titles.
_BOILERPLATE_RE = re.compile(r"the stream will (start|resume)")


def load_ocr_toc(path) -> list:
    """Read the Panopto Smart-OCR TOC JSON artifact. Return [] if missing."""
    path = Path(path)
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(data, list):
        return []
    return data


def _norm(s: str) -> str:
    """Normalize a string for fuzzy matching.

    Lowercase, fold Norwegian letters (ø->o, æ->ae, å->a) BEFORE NFKD since
    those don't decompose under NFKD, strip remaining diacritics via NFKD +
    dropping combining marks, replace non-alphanumeric with spaces, collapse
    whitespace.
    """
    if not s:
        return ""
    s = s.lower()
    # Explicit Norwegian folds (NFKD leaves ø/å/æ intact).
    s = s.replace("ø", "o").replace("æ", "ae").replace("å", "a")
    # Decompose and drop combining marks (é -> e, ü -> u, etc.).
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    # Non-alphanumeric -> space, collapse whitespace.
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _seg_start_seconds(seg) -> float:
    """Get a segment's start time in seconds, whether it's a raw Segment
    (`.start_seconds`) or a CleanedSegment (`.original.start_seconds`)."""
    val = getattr(seg, "start_seconds", None)
    if val is not None:
        return float(val)
    original = getattr(seg, "original", None)
    if original is not None and getattr(original, "start_seconds", None) is not None:
        return float(original.start_seconds)
    raise AttributeError("segment has no start_seconds (nor .original.start_seconds)")


def ocr_anchors(slides, ocr_toc, min_ratio: float = 0.6) -> list:
    """Build sorted, monotonic (time_seconds, slide_number) anchors from the TOC.

    For each non-blank, non-boilerplate caption, find the best-matching slide by
    normalized difflib ratio; keep the match if ratio >= min_ratio. Then sort by
    time and drop any anchor whose slide number falls below the running max, so
    slide numbers are non-decreasing over time.
    """
    if not slides or not ocr_toc:
        return []

    norm_titles = [(s.number, _norm(getattr(s, "title", "") or "")) for s in slides]

    raw_anchors = []
    for entry in ocr_toc:
        cap = (entry.get("cap") or "").strip()
        if not cap:
            continue
        ncap = _norm(cap)
        if not ncap or _BOILERPLATE_RE.search(ncap):
            continue

        best_ratio = 0.0
        best_number = None
        for number, ntitle in norm_titles:
            if not ntitle:
                continue
            ratio = SequenceMatcher(None, ncap, ntitle).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_number = number

        if best_number is not None and best_ratio >= min_ratio:
            raw_anchors.append((int(entry.get("t", 0)), int(best_number)))

    # Sort by time; enforce non-decreasing slide numbers.
    raw_anchors.sort(key=lambda a: a[0])
    anchors = []
    running_max = 0
    for t, number in raw_anchors:
        if number < running_max:
            continue
        running_max = number
        anchors.append((t, number))

    return anchors


def align_by_ocr(segments, slides, ocr_toc, min_ratio: float = 0.6):
    """Return a per-segment list of 1-based slide numbers, or None if the OCR
    TOC can't be trusted (fewer than 3 matched anchors)."""
    if not segments or not slides:
        return None

    anchors = ocr_anchors(slides, ocr_toc, min_ratio=min_ratio)
    if len(anchors) < 3:
        return None

    first_slide = anchors[0][1]
    result = []
    for seg in segments:
        t = _seg_start_seconds(seg)
        # Latest anchor with time <= segment start.
        slide_number = None
        for atime, anumber in anchors:
            if atime <= t:
                slide_number = anumber
            else:
                break
        if slide_number is None:
            # Before the first anchor.
            slide_number = first_slide
        result.append(slide_number)

    return result
