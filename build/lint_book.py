#!/usr/bin/env python3
"""Mechanical house-style linter for the book.

Deterministic (regex) check for banned terminology in student-facing content.
This is NOT the LLM QC harness (ai/qc/): it is a fast, exact, CI-able gate that
enforces the hard terminology bans recorded in workflow/course_boundaries.org.

Usage
-----
    python build/lint_book.py            # lint, exit 1 if any violation
    python build/lint_book.py --list     # list the enabled rules and exit
    python build/lint_book.py path ...   # lint only the given files/dirs

Suppressing a deliberate use
----------------------------
Put a suppression marker on the offending line (or the line above it):

    ... prose ...  # lint-ok: deadweight        (org/py/tex)
    ... prose ...  <!-- lint-ok: deadweight -->  (html/md)

The token after "lint-ok:" must match the rule id (or be "*" for any rule).

Adding / enabling a rule
------------------------
Edit RULES below. Each rule: id, pattern (case-insensitive regex), fix (the
preferred wording, shown in the message), and enabled. Keep ids short and
kebab-free (used in suppression markers). When you clean up the pre-existing
hits for a disabled rule, flip `enabled` to True.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# --- What to scan -----------------------------------------------------------
# Directories of student-facing / rendered content, relative to the repo root.
INCLUDE_DIRS = [
    "book/chapters",
    "book/foundations",
    "book/questions",
    "source_questions",
    "problem_sets",
    "slides/reveal",
    "exams",
]
INCLUDE_EXTS = {".org", ".html", ".md", ".tex"}

# Skip non-rendered scaffolding (planning notes, plans, rework logs, backups).
# Matched as case-insensitive substrings of the path relative to the repo root.
EXCLUDE_SUBSTRINGS = [
    "_notes", "_plan", "_rework", "test_chapter", "/drafts/experimental",
    ".min.", "/lib/", "/assets/",
    "/past_exams/",  # historical records — do not rewrite past exam wording
]

# --- The rules --------------------------------------------------------------
# NB: several course_boundaries.org bans (Pareto, Kaldor–Hicks, "Coase theorem")
# are currently disabled because the pre-existing question bank is full of them
# and needs a separate cleanup pass. Enable each once its hits are cleared.
RULES = [
    {
        "id": "deadweight",
        "pattern": r"dead[ -]?weight",
        "fix": '"efficiency loss" (or describe it plainly as value lost to no one)',
        "enabled": True,
    },
    {
        "id": "pareto",
        "pattern": r"pareto",
        "fix": '"total surplus" / "real costs and benefits"',
        "enabled": True,
    },
    {
        "id": "kaldor-hicks",
        "pattern": r"kaldor[ –—-]?hicks",
        "fix": '"total surplus" / "raises overall value"',
        "enabled": True,
    },
    {
        "id": "coase-theorem",
        "pattern": r"coase(an)?\s+theorem",
        "fix": '"Coasean benchmark"',
        "enabled": True,
    },
    # --- plain-language / style bans (see workflow/feedback_question_writing.md) ---
    {
        # Prose semicolons are banned house-wide: Henrik's plain style prefers a
        # period + new sentence (sometimes a comma, or "and"/"but"). This rule only
        # looks at PROSE: `skip_code` drops org #+begin_src/export/quote blocks,
        # markdown ``` fences, and #+keyword / "# " comment lines, and strips HTML
        # entities (&euro;) and LaTeX \; before matching, so a bare ";" is reliable.
        # Restricted to .org/.md (CSS/JS in .html and LaTeX syntax in .tex make a
        # bare-";" rule unworkable there).
        "id": "semicolon",
        "pattern": r";",
        "fix": 'plain punctuation — a period + new sentence, a comma, or "and"/"but"',
        "enabled": True,
        "exts": {".org", ".md"},
        "skip_code": True,
    },
    {
        "id": "tail-risk",
        "pattern": r"tail[ -]?risk|tort[ -]tail",
        "fix": 'plain language (e.g. "the risk", or "losses beyond the firm\'s assets")',
        "enabled": True,
    },
    {
        # bare "pro rata" / "pro-rata"; the parenthetical gloss "(pro rata)" is allowed
        "id": "pro-rata-bare",
        "pattern": r"(?<!\()pro[ -]rata",
        "fix": 'plain phrasing ("in proportion to what they already own"); keep "pro rata" only as a parenthetical gloss',
        "enabled": True,
    },
    {
        # generic good-answer-box filler (name the determinants instead)
        "id": "filler-conditional",
        "pattern": r"reaches a conditional conclusion|concludes conditionally",
        "fix": 'name the specific determinants the conclusion turns on, or cut the phrase',
        "enabled": True,
    },
]

SUPPRESS_RE = re.compile(r"lint-ok:\s*([^\s*]+|\*)", re.IGNORECASE)

# --- prose view (for `skip_code` rules, e.g. the semicolon ban) ---------------
# Non-prose semicolon sources that must never trip a bare-";" rule.
ENTITY_RE = re.compile(r"&[#0-9A-Za-z]+;")   # &euro; &amp; &#8364;
LATEX_SEMI_RE = re.compile(r"\\;")            # LaTeX thin space
MATH_RE = re.compile(r"\\\(.*?\\\)|\\\[.*?\\\]")  # inline \(..\) / \[..\] math
KEYWORD_RE = re.compile(r"^\s*#\+")          # org #+KEYWORD lines
COMMENT_RE = re.compile(r"^\s*#(\s|$)")      # org / md "# " comment lines
URLISH_RE = re.compile(r"https?://|\.js\b|\.css\b|<style|<script|</script|</style")


def build_prose_view(lines: list[str], ext: str) -> tuple[list[bool], list[str]]:
    """Return (skip, clean) for a file.

    skip[i] is True when line i is code/markup/comment that `skip_code` rules must
    ignore: inside an org #+begin_src/#+begin_export/#+begin_quote block, inside a
    markdown ``` fence, a #+keyword or "# " comment line, or a URL/markup line.
    clean[i] is the line with HTML entities and LaTeX "\\;" removed so that any
    remaining ";" is genuine prose punctuation.
    """
    skip = [False] * len(lines)
    clean = list(lines)
    block_end = None   # org block terminator we are waiting for, else None
    md_fence = False
    for i, line in enumerate(lines):
        low = line.strip().lower()
        if ext == ".org":
            if block_end is not None:
                skip[i] = True
                if low.startswith(block_end):
                    block_end = None
                continue
            if low.startswith("#+begin_src"):
                block_end = "#+end_src"; skip[i] = True; continue
            if low.startswith("#+begin_export"):
                block_end = "#+end_export"; skip[i] = True; continue
            if low.startswith("#+begin_quote"):   # quotations are verbatim
                block_end = "#+end_quote"; skip[i] = True; continue
        elif ext in {".md", ".markdown"}:
            if low.startswith("```"):
                md_fence = not md_fence; skip[i] = True; continue
            if md_fence:
                skip[i] = True; continue
        if KEYWORD_RE.match(line) or COMMENT_RE.match(line) or URLISH_RE.search(line):
            skip[i] = True; continue
        clean[i] = MATH_RE.sub("", LATEX_SEMI_RE.sub("", ENTITY_RE.sub("", line)))
    return skip, clean


def rel_display(path: Path) -> str:
    """Repo-relative path for display/exclusion; falls back for out-of-repo files."""
    try:
        return path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def iter_files(targets: list[Path]) -> list[Path]:
    files: list[Path] = []
    for target in targets:
        candidates = [target] if target.is_file() else sorted(target.rglob("*"))
        for path in candidates:
            if not path.is_file() or path.suffix.lower() not in INCLUDE_EXTS:
                continue
            rel = rel_display(path).lower()
            if any(sub in rel for sub in EXCLUDE_SUBSTRINGS):
                continue
            files.append(path)
    return files


def suppressed_ids(line: str) -> set[str]:
    return {m.lower() for m in SUPPRESS_RE.findall(line)}


def lint(files: list[Path], rules: list[dict]) -> list[tuple[Path, int, str, str, str]]:
    violations = []
    compiled = [(r, re.compile(r["pattern"], re.IGNORECASE)) for r in rules]
    for path in files:
        ext = path.suffix.lower()
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        # Only built when a rule needs the prose view; cheap enough to always build.
        skip, clean = build_prose_view(lines, ext)
        for i, line in enumerate(lines):
            # A line is suppressed by a marker on itself or the line above.
            allow = suppressed_ids(line)
            if i > 0:
                allow |= suppressed_ids(lines[i - 1])
            for rule, rx in compiled:
                if rule["id"] in allow or "*" in allow:
                    continue
                if rule.get("exts") and ext not in rule["exts"]:
                    continue
                if rule.get("skip_code"):
                    if skip[i]:
                        continue
                    target = clean[i]
                else:
                    target = line
                m = rx.search(target)
                if m:
                    violations.append((path, i + 1, rule["id"], m.group(0), rule["fix"]))
    return violations


def main() -> int:
    ap = argparse.ArgumentParser(description="Mechanical house-style linter for the book.")
    ap.add_argument("paths", nargs="*", help="Files or dirs to lint (default: the book).")
    ap.add_argument("--list", action="store_true", help="List enabled rules and exit.")
    ap.add_argument("--all-rules", action="store_true", help="Run disabled rules too.")
    args = ap.parse_args()

    rules = [r for r in RULES if r["enabled"] or args.all_rules]
    if args.list:
        for r in RULES:
            state = "on " if r["enabled"] else "off"
            print(f"  [{state}] {r['id']:<14} /{r['pattern']}/  -> {r['fix']}")
        return 0

    if args.paths:
        targets = [Path(p).resolve() for p in args.paths]
    else:
        targets = [REPO_ROOT / d for d in INCLUDE_DIRS if (REPO_ROOT / d).exists()]

    files = iter_files(targets)
    violations = lint(files, rules)

    if not violations:
        print(f"book lint: OK ({len(files)} files, {len(rules)} rule(s) enabled)")
        return 0

    for path, line_no, rule_id, hit, fix in violations:
        print(f"{rel_display(path)}:{line_no}: banned [{rule_id}] \"{hit}\" -> use {fix}")
    print(f"\nbook lint: {len(violations)} violation(s) in {len(files)} files scanned.")
    print('Suppress a deliberate use with a "lint-ok: <rule-id>" marker on the line.')
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
