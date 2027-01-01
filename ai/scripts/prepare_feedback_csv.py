#!/usr/bin/env python3
"""Prepare a feedback CSV from student submissions.

Extracts text from PDF/DOCX files, detects group submissions (identical
content), splits into per-question answers, and writes a CSV ready for the /feedback
skill.  Student names are never included in the output CSV.

A separate groups reference file (with names) is written for the instructor.

Usage:
    python3 prepare_feedback_csv.py \
        --submissions-dir /path/to/student/folders \
        --config assignment_config.json \
        --output feedback_input.csv

Prereqs:
    pip install pdfplumber python-docx
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import pathlib
import re
import sys
from typing import Optional

import pdfplumber
import docx


# ── Text extraction ──────────────────────────────────────────────────

def extract_pdf(path: pathlib.Path) -> str:
    pages = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
    return "\n\n".join(pages)


def extract_docx(path: pathlib.Path) -> str:
    doc = docx.Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs)


def extract_txt(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def extract_text(path: pathlib.Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return extract_pdf(path)
    elif suffix == ".docx":
        return extract_docx(path)
    elif suffix in (".txt", ".html", ".htm"):
        return extract_txt(path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")


# ── Preprocessing ────────────────────────────────────────────────────

def preprocess_text(text: str) -> str:
    """Remove bare page numbers and common PDF artifacts."""
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        # Skip lines that are just a page number (1–3 digits, optional whitespace)
        if re.match(r"^\s*\d{1,3}\s*$", line):
            continue
        cleaned.append(line)
    return "\n".join(cleaned)


# ── Folder parsing ───────────────────────────────────────────────────

def parse_student_id(folder_name: str) -> str:
    m = re.search(r"\((S\d+)\)", folder_name)
    return m.group(1) if m else folder_name


def parse_student_name(folder_name: str) -> str:
    return folder_name.split("(")[0].strip().rstrip(",").strip()


# ── Deduplication ────────────────────────────────────────────────────

def normalize_for_dedup(text: str) -> str:
    """Collapse whitespace and lowercase for duplicate detection."""
    return re.sub(r"\s+", " ", text.lower()).strip()


# ── Answer splitting ─────────────────────────────────────────────────


def get_patterns(q: dict) -> list[str]:
    """Get patterns from a question dict, handling both singular and plural keys."""
    # Try start_patterns (array) first, then start_pattern (string)
    pats = q.get("start_patterns", [])
    if not pats:
        single = q.get("start_pattern", "")
        if single:
            pats = [single]
    return pats


def find_boundary(text: str, patterns: list[str]) -> Optional[int]:
    """Return the character index of the earliest regex match, or None."""
    best = None
    for pat in patterns:
        m = re.search(pat, text)
        if m and (best is None or m.start() < best):
            best = m.start()
    return best


def split_answers(
    full_text: str,
    questions: list[dict],
    end_patterns: list[str],
    student_id: str,
) -> dict[str, str]:
    """Split submission into per-question segments.

    Returns {label: answer_text}.  Uses [SPLIT_FAILED] when a boundary
    cannot be found.
    """
    text = preprocess_text(full_text)
    result: dict[str, str] = {}
    remaining = text

    for i, q in enumerate(questions):
        label = q["label"]

        if i == 0:
            # First question: starts at beginning
            if len(questions) > 1:
                next_pats = get_patterns(questions[1])
                boundary = find_boundary(remaining, next_pats)
                if boundary is not None:
                    result[label] = remaining[:boundary].strip()
                    remaining = remaining[boundary:]
                else:
                    print(f"  WARNING [{student_id}]: "
                          f"Could not find start of {questions[1]['label']}")
                    result[label] = remaining.strip()
                    for later in questions[1:]:
                        result[later["label"]] = "[SPLIT_FAILED]"
                    return result
            else:
                end_pos = find_boundary(remaining, end_patterns)
                result[label] = (remaining[:end_pos].strip()
                                 if end_pos is not None
                                 else remaining.strip())
                return result
        else:
            # Subsequent questions
            if i + 1 < len(questions):
                next_pats = get_patterns(questions[i + 1])
                boundary = find_boundary(remaining, next_pats)
                if boundary is not None:
                    result[label] = remaining[:boundary].strip()
                    remaining = remaining[boundary:]
                else:
                    print(f"  WARNING [{student_id}]: "
                          f"Could not find start of {questions[i + 1]['label']}")
                    end_pos = find_boundary(remaining, end_patterns)
                    result[label] = (remaining[:end_pos].strip()
                                     if end_pos is not None
                                     else remaining.strip())
                    for later in questions[i + 1:]:
                        result[later["label"]] = "[SPLIT_FAILED]"
                    return result
            else:
                # Last included question: trim at end_patterns
                end_pos = find_boundary(remaining, end_patterns)
                result[label] = (remaining[:end_pos].strip()
                                 if end_pos is not None
                                 else remaining.strip())

    return result


# ── Main ─────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepare a feedback CSV from student submissions."
    )
    parser.add_argument(
        "--submissions-dir", required=True,
        help="Directory containing student folders (e.g. 'Name (StudentID)/')",
    )
    parser.add_argument(
        "--config", required=True,
        help="JSON config with questions, good-answer boxes, and split patterns",
    )
    parser.add_argument(
        "--output", default="feedback_input.csv",
        help="Output CSV path (default: feedback_input.csv)",
    )
    args = parser.parse_args()

    submissions_dir = pathlib.Path(args.submissions_dir)
    config_path = pathlib.Path(args.config)
    output_path = pathlib.Path(args.output)

    if not submissions_dir.is_dir():
        print(f"ERROR: Not a directory: {submissions_dir}", file=sys.stderr)
        sys.exit(1)

    config = json.loads(config_path.read_text(encoding="utf-8"))
    questions = config["questions"]
    end_patterns = config.get("end_patterns", [])

    # ── 1. Discover student folders ──────────────────────────────────
    student_dirs = sorted(
        d for d in submissions_dir.iterdir()
        if d.is_dir() and re.search(r"\(S\d+\)", d.name)
    )
    print(f"Found {len(student_dirs)} student folders.\n")

    # ── 2. Extract text ─────────────────────────────────────────────
    extractions: list[tuple[str, str, str]] = []  # (sid, sname, text)
    for sdir in student_dirs:
        sid = parse_student_id(sdir.name)
        sname = parse_student_name(sdir.name)

        files = [f for f in sdir.iterdir() if f.is_file()]
        if len(files) != 1:
            print(f"  WARNING [{sid}]: Expected 1 file, found {len(files)} — skipping")
            continue

        try:
            text = extract_text(files[0])
        except Exception as e:
            print(f"  ERROR [{sid}]: {e}")
            continue

        extractions.append((sid, sname, text))

    # ── 3. Detect groups (identical submissions) ─────────────────────
    hash_to_members: dict[str, list[tuple[str, str]]] = {}
    hash_to_text: dict[str, str] = {}

    for sid, sname, text in extractions:
        h = hashlib.sha256(normalize_for_dedup(text).encode()).hexdigest()[:16]
        hash_to_members.setdefault(h, []).append((sid, sname))
        hash_to_text[h] = text  # keep original

    n_solo = sum(1 for g in hash_to_members.values() if len(g) == 1)
    n_groups = sum(1 for g in hash_to_members.values() if len(g) > 1)
    print(f"Unique submissions: {len(hash_to_members)} "
          f"({n_solo} solo, {n_groups} groups)\n")

    # ── 4. Split + build rows ────────────────────────────────────────
    rows: list[dict[str, str]] = []
    warnings: list[str] = []

    for h, members in sorted(hash_to_members.items(), key=lambda kv: kv[1][0][0]):
        text = hash_to_text[h]
        sids = ";".join(sid for sid, _ in members)

        if len(members) > 1:
            names = ", ".join(f"{sname} ({sid})" for sid, sname in members)
            print(f"Group [{sids}]: {names}")
        else:
            print(f"Solo  [{sids}]: {members[0][1]}")

        parts = split_answers(text, questions, end_patterns, sids)

        for q in questions:
            label = q["label"]
            answer = parts.get(label, "[SPLIT_FAILED]")
            if "[SPLIT_FAILED]" in answer:
                warnings.append(f"{sids}_{label}")

            rows.append({
                "student_id": sids,
                "question_label": label,
                "question_text": q["text"],
                "answer_text": answer,
                "goodanswer_box": q.get("goodanswer", ""),
            })

    # ── 5. Write output CSV (no names) ───────────────────────────────
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "student_id", "question_label",
        "question_text", "answer_text", "goodanswer_box",
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # ── 6. Write groups reference (with names, for instructor) ───────
    groups_path = output_path.with_name(output_path.stem + "_groups.csv")
    with open(groups_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["student_id", "student_name", "group_members"]
        )
        writer.writeheader()
        for h, members in sorted(hash_to_members.items(), key=lambda kv: kv[1][0][0]):
            group_ids = ";".join(sid for sid, _ in members)
            for sid, sname in members:
                writer.writerow({
                    "student_id": sid,
                    "student_name": sname,
                    "group_members": group_ids,
                })

    # ── 7. Summary ───────────────────────────────────────────────────
    unique = len(hash_to_members)
    nq = len(questions)
    print(f"\nWrote {len(rows)} rows "
          f"({unique} unique submissions × {nq} questions) to {output_path}")
    print(f"Wrote student/group reference to {groups_path}")

    if warnings:
        print(f"\nWARNINGS ({len(warnings)}) — review these rows:")
        for w in warnings:
            print(f"  - {w}")
    else:
        print("\nNo warnings. Review the CSV before running the /feedback skill.")


if __name__ == "__main__":
    main()
