# Lecture transcript scripts

Helpers that turn a lecture recording into a slide-aligned, annotated transcript
PDF (the lecture's NotebookLM source) and the student-site reading pages.

> **Source of truth is the `transcript` skill, not this folder.** The current
> pipeline is **Claude-native**: the driving Claude
> session hand-authors the clean, slide-aligned transcript in
> `../published/<lecture>.md` from the recording's SRT captions + the slide
> table-of-contents, and the **site build** (`build/build_site.py`,
> `build/build_notebooklm.py`) does the slide alignment and renders the annotated
> PDF. See `teach/.claude/skills/transcript/SKILL.md` for the end-to-end steps.

## Current flow (short version)

1. Pull the SRT captions + slide TOC from the recording into `../raw_transcripts/`
   (`<YYYY-MM-DD>_lec<NN>_en.srt` + `_en_ocr_toc.json`).
2. Hand-author `../published/<lecture>.md` — one `## Slide N — <exact slide title>`
   block per slide (the build joins blocks to slides by exact title match; see the
   skill for the alignment/number rules).
3. Build the site and the NotebookLM PDFs. `build_notebooklm.py` imports
   `annotate_slides.py` to render each per-deck annotated PDF.

## Scripts

**Live — used by the site build:**

| Script | Purpose |
|--------|---------|
| `annotate_slides.py` | Renders a per-deck **annotated PDF** (slide image + narration) via `build_from_texts()`. Imported by `build/build_notebooklm.py`. Self-contained (pymupdf only). |

**Library modules — the OCR-alignment path imports these:**

| Script | Purpose |
|--------|---------|
| `align_ocr.py` | **Deterministic** slide alignment from the slide TOC. |
| `parse_transcript.py` | Parse SRT-style captions into segments. |
| `clean_transcript.py` | Filler/smoothing helpers. Its deterministic `FILLER_PATTERNS` are a useful reference when hand-authoring a transcript. |

## Output format (annotated transcript)

```markdown
# Lecture Transcript: <deck>

## About This Document

This is a transcript of lectures from this course...

**Slide deck:** <deck>.pdf
**Lecture date(s):** ...

---

## Slide 1 — <slide title>

<what was said under this slide>

## Slide 2 — <slide title>

...
```
