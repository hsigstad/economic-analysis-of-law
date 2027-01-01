#!/usr/bin/env python3
"""
build/build_notebooklm.py — assemble the student-facing NotebookLM source files.

Writes a self-contained folder of INDIVIDUAL source files (plus one "download
all" zip and an index.html) that students upload to their own NotebookLM. It is
meant to be run into the assembled site, e.g.

    python build/build_site.py --assemble _site
    python build/build_notebooklm.py --out _site/notebooklm

so the files ship at <site>/notebooklm/ and nothing generated is committed.

The course book ships as a PDF (book_course.pdf), not markdown: NotebookLM's
citation "View source" scrolls reliably in a PDF (anchored by page) but fails on
a long markdown/text source — see the book block in main().

Why individual files (not just a zip): NotebookLM does NOT overwrite a source
that already exists with the same name. After the first upload, a student who
wants the latest lecture should download only the NEW file(s) since last time,
not re-upload a whole zip (which would duplicate everything). So every source is
offered as its own stably-named file; the zip is only a convenience for the very
first setup.

Current contents are the STATIC materials that exist before teaching starts:
the course book, foundations toolkit, guide files, syllabus, and past exams.
Lecture transcripts and slides are added per-lecture through the term (see
workflow/notebooklm_routine.org); the index reserves a section for them.
The copyright Cooter chapters PDF is never included.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import html
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

# How many of the most-recently-updated files to flag as "new" (green) on the
# index page, so students can see at a glance which sources changed since they
# last synced their NotebookLM (which never overwrites a same-named source).
GREEN_LATEST = 10


def clean_markdown(text):
    """Strip pandoc/org artifacts that leak into the converted markdown and show
    as literal clutter in NotebookLM. Removes: heading attribute blocks
    (``## H {#a .unnumbered html_container_class="…"}`` → ``## H``); fenced-div
    markers (``::: examplebox`` … ``:::``), preserving a div's ``data-title`` as a
    bold line; and leaked org keyword lines (``#+PROPERTY:``, ``#+ATTR_HTML:``,
    ``#+CAPTION:``, …). Content inside the divs is kept — only the scaffolding
    markers go."""
    # Heading attribute blocks: "### Heading {…}" -> "### Heading"
    text = re.sub(r"(?m)^(#{1,6} .*?)\s*\{[^}\n]*\}\s*$", r"\1", text)
    # Fenced div openers carrying a title -> keep the title as a bold line.
    text = re.sub(r'(?m)^:::+\s*\{[^}\n]*data-title="([^"]*)"[^}\n]*\}\s*$',
                  r"**\1**", text)
    # Any remaining fenced-div marker line (opener ":::: name" or bare close).
    text = re.sub(r"(?m)^:::+.*$", "", text)
    # Leaked org keyword/property lines (#+PROPERTY:, #+ATTR_*, #+CAPTION: …).
    text = re.sub(r"(?m)^#\+[A-Za-z].*$\n?", "", text)
    # Collapse the blank runs the deletions leave behind.
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def clean_md_file(path):
    """Apply clean_markdown to a file in place."""
    p = pathlib.Path(path)
    p.write_text(clean_markdown(p.read_text(encoding="utf-8")), encoding="utf-8")


def run(cmd):
    """Run a command, returning True on success (never raises)."""
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"  · WARN command failed ({' '.join(map(str, cmd))}): {e}")
        return False


def org_to_md(src, dst, expand_includes=False):
    """Convert an org file to markdown via pandoc (optionally expanding
    #+INCLUDE directives with Emacs first). Returns True on success."""
    src = pathlib.Path(src)
    if not src.exists():
        print(f"  · WARN missing org source: {src}")
        return False
    org_in = src
    tmp = None
    if expand_includes:
        tmp = pathlib.Path(tempfile.mkstemp(suffix=".org")[1])
        ok = run([
            "emacs", "--batch",
            "--eval", "(require 'org)",
            "--eval", "(require 'ox)",
            "--eval", f'(find-file "{src}")',
            "--eval", "(org-export-expand-include-keyword nil)",
            "--eval", f'(write-file "{tmp}")',
        ])
        if not ok or not tmp.exists() or tmp.stat().st_size == 0:
            print(f"  · WARN could not expand includes for {src.name}")
            return False
        org_in = tmp
    ok = run(["pandoc", str(org_in), "-f", "org", "-t", "markdown",
              "--wrap=none", "-o", str(dst)])
    if tmp:
        tmp.unlink(missing_ok=True)
    if ok:
        clean_md_file(dst)
        print(f"  · {dst.name} ← {src.relative_to(ROOT)}")
    return ok


def md_to_pdf(src, dst, title=None):
    """Render markdown → PDF with NO texlive: pandoc builds a standalone HTML page
    (MathJax for any math), then headless Chromium prints it (see html_to_pdf) —
    the CI runner ships Chromium but not LaTeX. Images are dropped first (NotebookLM
    extracts a PDF as text, so images don't pass through and a missing figure would
    only clutter the render). Returns True on success (never raises)."""
    src = pathlib.Path(src)
    text = src.read_text(encoding="utf-8")
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)   # ![alt](src) -> alt
    clean = pathlib.Path(tempfile.mkstemp(suffix=".md")[1])
    clean.write_text(text, encoding="utf-8")
    html_tmp = pathlib.Path(tempfile.mkstemp(suffix=".html")[1])
    # No --toc: a per-PS bundle is short and already has clear section headings, so
    # an auto table of contents is just an extra leading page.
    args = ["pandoc", str(clean), "-f", "markdown", "-t", "html5", "--standalone",
            "--mathjax", "-o", str(html_tmp)]
    if title:
        args += ["--metadata", f"title={title}"]
    ok = run(args)
    clean.unlink(missing_ok=True)
    if ok:
        ok = html_to_pdf(html_tmp, dst)
    html_tmp.unlink(missing_ok=True)
    return ok


def _find_chromium():
    """Locate a Chromium/Chrome binary. GitHub's ubuntu-latest runners ship
    google-chrome-stable; dev boxes ship chromium. Returns a path or None."""
    for name in ("google-chrome", "google-chrome-stable", "chromium",
                 "chromium-browser", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


# Injected before rendering to hide the site's screen-only navigation, interactive
# controls and the collapse chevrons/arrows so they don't bleed into the PDF.
_PRINT_CSS = (
    "<style>@media print{"
    ".mobile-back-button,.book-nav,.toc-settings,.toc-settings-header,"
    ".retry-btn,.continue-btn,.feedback-buttons,"
    ".box-chevron,.box-arrow,.exam-question-arrow,.exam-subbox-arrow"
    "{display:none !important}}</style>"
)

# Injected to force every collapsible body open BEFORE the PDF is captured —
# otherwise the content ships collapsed and is silently dropped. Two different
# collapse mechanisms are in play and CSS alone cannot beat either reliably:
#   - the data-title pedagogical boxes (worked examples, assumption/awareness/
#     example/intuition/… boxes) clip their `.box-content` via a max-height rule
#     keyed on a `box-expanded` class the UI toggles — and that rule is both
#     !important and more specific than a plain `.box-content` override;
#   - the exam blocks hide `.exam-*-content` / `.question-feedback` via inline
#     `display:none`.
# So instead we (a) add the page's own `box-expanded` class, and (b) set INLINE
# !important styles, which outrank any author stylesheet rule regardless of
# specificity. Runs on `load`, after the box-building scripts have run. All of
# this content is in the HTML already (collapse/activation is UI, not release
# gating — gated solutions are omitted at build time), so expanding matches the
# old pandoc+xelatex PDF, which included it all via org→md.
_EXPAND_JS = (
    "<script>window.addEventListener('load',function(){"
    "document.querySelectorAll('.box-content').forEach(function(c){"
    "if(c.parentElement)c.parentElement.classList.add('box-expanded');"
    "c.style.setProperty('display','block','important');"
    "c.style.setProperty('max-height','none','important');"
    "c.style.setProperty('overflow','visible','important');});"
    "document.querySelectorAll('.exam-question-content,.exam-subbox-content,"
    ".question-feedback').forEach(function(c){"
    "c.style.setProperty('display','block','important');"
    "c.style.setProperty('max-height','none','important');});"
    "});</script>"
)


def html_to_pdf(html_src, dst):
    """Render a built HTML page to PDF with headless Chromium. Unlike the
    xelatex path this keeps figures and MathJax-rendered math and needs no
    LaTeX. Returns True on success (never raises)."""
    chrome = _find_chromium()
    if not chrome:
        # Loud but non-fatal: emit a GitHub Actions annotation so a runner
        # missing Chrome shows up in the run SUMMARY instead of silently shipping
        # the degraded markdown book (worse NotebookLM cite→source). The "never
        # missing" fallback still runs — the book ships, just as .md.
        print("::warning title=NotebookLM book PDF::No Chromium/Chrome found — "
              "book_course.pdf NOT rendered; shipping the markdown fallback. "
              "Ensure Chrome/Chromium is available on the runner.")
        return False
    html_src = pathlib.Path(html_src).resolve()
    # Write a sibling temp file (same dir) so inline base64 images, relative
    # lib/ assets and the CDN MathJax all resolve exactly as for the live page.
    text = html_src.read_text(encoding="utf-8")
    inject = _PRINT_CSS + _EXPAND_JS
    text = (text.replace("</head>", inject + "</head>", 1)
            if "</head>" in text else inject + text)
    tmp_html = html_src.with_name(html_src.stem + ".print.tmp.html")
    tmp_html.write_text(text, encoding="utf-8")
    profile = pathlib.Path(tempfile.mkdtemp(prefix="chrome-profile-"))
    try:
        ok = run([
            chrome, "--headless=new", "--no-sandbox", "--disable-gpu",
            f"--user-data-dir={profile}", "--no-pdf-header-footer",
            "--virtual-time-budget=90000",      # let MathJax (CDN) finish
            "--run-all-compositor-stages-before-draw",
            f"--print-to-pdf={dst}", tmp_html.as_uri(),
        ])
        ok = ok and pathlib.Path(dst).exists()
    finally:
        tmp_html.unlink(missing_ok=True)
        shutil.rmtree(profile, ignore_errors=True)
    if ok:
        print(f"  · {pathlib.Path(dst).name} ← book/{html_src.name} (Chromium PDF)")
    return ok


def concat_pdfs(parts, dst):
    """Concatenate the PDF files in `parts` (in order) into `dst` via pymupdf.
    Non-existent parts are skipped. Returns True if `dst` was written. On a concat
    error, falls back to copying the first part alone so the source still ships."""
    parts = [pathlib.Path(p) for p in parts if p and pathlib.Path(p).is_file()]
    if not parts:
        return False
    if len(parts) == 1:
        shutil.copy(parts[0], dst)
        return True
    try:
        import pymupdf
        doc = pymupdf.open()
        for p in parts:
            with pymupdf.open(str(p)) as srcdoc:
                doc.insert_pdf(srcdoc)
        doc.save(str(dst), deflate=True, garbage=4)
        doc.close()
        return True
    except Exception as e:
        print(f"  · WARN pdf concat failed ({dst.name}): {e}; shipping first part only")
        try:
            shutil.copy(parts[0], dst)
            return True
        except Exception:
            return False


def load_deck_tools():
    """Import the sibling site builders used to render per-deck annotated PDFs
    (shared by the problem-set fold in §5b and the lecture decks in §6). Returns
    (build_site, studentsite, annotate_slides, cfg, course, deck_pdfs); every entry
    is None if the import fails, so deck rendering silently degrades rather than
    aborting the whole build."""
    sys.path.insert(0, str(ROOT / "build"))
    sys.path.insert(0, str(ROOT / "ai" / "notebooklm" / "scripts"))
    try:
        import build_site          # sibling: supplies CFG + DECK_PDF_SOURCES
        import studentsite          # shared builder: per-deck merge
        import annotate_slides      # per-deck annotated-PDF renderer
    except Exception as e:
        print(f"  · WARN per-deck materials unavailable (import failed: {e})")
        return (None, None, None, None, None, None)
    cfg = build_site.CFG
    course = studentsite.load_course(cfg)
    return (build_site, studentsite, annotate_slides, cfg, course,
            build_site.DECK_PDF_SOURCES)


# ---------------------------------------------------------------------------
# Feedback-notebook sources — a SEPARATE deliverable from the student study
# sources above. These are the "What a Good Answer Includes" sources for the
# instructor's PS FEEDBACK notebook. Unlike everything else in this file, they
# are written to a FIXED repo path (ai/notebooklm/feedback/) and committed,
# because the instructor loads them into a private notebook by hand — they are
# NOT part of the student site. Two variants are produced from the authoritative
# solution org so the boxes (and solutions) never drift: box-only, and
# box+solution (for A/B-testing feedback quality). See feedback_guide.md §4.
# ---------------------------------------------------------------------------
FEEDBACK_DIR = ROOT / "ai" / "notebooklm" / "feedback"
PS1_SOLUTION_ORG = ROOT / "problem_sets" / "1tort_solution.org"

_FB_ORDER = ["1a", "1b", "2a", "2b", "3a", "3b"]
_FB_QTITLE = {
    "1a": "1(a) — Designing compliance under firm liability",
    "1b": "1(b) — Why fine the firm rather than only the individuals",
    "2a": "2(a) — Should the auditor's wealth matter?",
    "2b": "2(b) — Why the big four dominate",
    "3a": "3(a) — Is McDonald's negligent (= socially inefficient)?",
    "3b": "3(b) — Would strict liability be a good rule?",
}
_FB_QCONTEXT = {
    "1a": "A bank faces a large sanction if employees fail to comply with AML procedures even without senior-management involvement. Analyze how the bank should ensure compliance, and which factors determine the design of its compliance arrangements.",
    "1b": "Why might policymakers impose large fines on the firm for AML failures by individual employees or subsidiaries, rather than relying solely on sanctions against those individuals?",
    "2a": "Two equally competent, equally priced audit firms differ only in that firm A is wealthier (more assets, less debt). Should this matter for which auditor you choose? Why?",
    "2b": 'Use your answer to (a) to give an economic argument for why auditing is dominated by four large firms (the "big four").',
    "3a": 'With "negligent" defined as socially inefficient, which factors determine whether McDonald\'s should be considered negligent?',
    "3b": "Assume McDonald's had strict liability for any harm caused by its coffee. Would that be a good rule? Why/why not?",
}
_FB_QHEADER = {
    "1": "Question 1 — Enforcement, Compliance & Firm Liability",
    "2": "Question 2 — Auditor Wealth & the Big Four",
    "3": "Question 3 — The McDonald's Coffee Case",
}
_FB_GUARDRAIL = (
    "**Guardrail for the feedback AI.** The example solution shown under each "
    "sub-question is ONE correct approach, not a template the student must match. "
    "Use it to check whether the student's economic reasoning is sound; credit "
    "valid alternative approaches and frameworks; give diagnostic, transferable "
    "feed-forward rather than listing what the solution said; and never reveal or "
    "quote the example solution back to the student. Numbers in the solution are "
    "illustrative and not required."
)


def _pandoc_org_str(org_text):
    """Convert an org snippet to a markdown string via pandoc (org comments are
    dropped by the reader; pandoc's quote/apostrophe escaping is undone)."""
    res = subprocess.run(
        ["pandoc", "-f", "org", "-t", "markdown", "--wrap=none"],
        input=org_text, capture_output=True, text=True)
    out = res.stdout.replace("\\'", "'").replace('\\"', '"')
    return re.sub(r"\n{3,}", "\n\n", out).strip()


def _parse_ps1_solution(path):
    """Return {subq: {"box": org, "solution": org}} parsed from the solution org.
    The goodanswer box is the text between #+begin_goodanswer/#+end_goodanswer;
    the solution is the remaining sub-question body (org comments dropped later)."""
    lines = path.read_text().splitlines()
    q = sub = None
    in_box = False
    boxes, sols = {}, {}
    top_re = re.compile(r"^\* +([123])\.")
    sub_re = re.compile(r"^\*+ +\(([ab])\)")
    for ln in lines:
        m_top = top_re.match(ln)
        if m_top:
            q, sub = m_top.group(1), None
            continue
        m_sub = sub_re.match(ln)
        if q and m_sub:
            sub = f"{q}{m_sub.group(1)}"
            boxes[sub], sols[sub] = [], []
            in_box = False
            continue
        if sub is None:
            continue  # meta text before the first sub-question (notes/intros)
        if ln.strip() == "#+begin_goodanswer":
            in_box = True
            continue
        if ln.strip() == "#+end_goodanswer":
            in_box = False
            continue
        (boxes[sub] if in_box else sols[sub]).append(ln)
    return {
        k: {"box": "\n".join(boxes.get(k, [])).strip(),
            "solution": "\n".join(sols.get(k, [])).strip()}
        for k in _FB_ORDER
    }


def generate_ps1_feedback_sources():
    """Write the two PS1 feedback-notebook sources into ai/notebooklm/feedback/."""
    if not PS1_SOLUTION_ORG.exists():
        print("  · WARN PS1 solution org missing — skipped feedback sources")
        return
    data = _parse_ps1_solution(PS1_SOLUTION_ORG)
    box_md = {k: _pandoc_org_str(v["box"]) for k, v in data.items()}
    sol_md = {k: _pandoc_org_str(v["solution"]) for k, v in data.items()}

    a = [
        '# PS1 — "What a Good Answer Includes" (feedback-notebook source)',
        "",
        "Orienting guidance for the Feedback GPT, one box per sub-question. Per "
        "`feedback_guide.md` §4, treat each box as authoritative guidance on scope, "
        "central frameworks, and key margins for that sub-question — NOT as a "
        "checklist or model answer, and do not quote it back to the student.",
        "",
        "**This file contains no example solutions** — it is safe to add as a source "
        "to the Feedback notebook. For the variant that also includes the full worked "
        "solutions, see `ps1_good_answer_with_solutions.md`.",
        "",
        "_Generated by `build/build_notebooklm.py` from `problem_sets/1tort_solution.org` — edit the org, not this file._",
    ]
    b = [
        "# PS1 — Good-answer guidance + worked solutions (feedback-notebook source, variant B)",
        "",
        "Same orienting boxes as `ps1_good_answer.md`, plus the full example solution "
        "under each sub-question. Use this to A/B-test feedback quality against the "
        "box-only version.",
        "",
        _FB_GUARDRAIL,
        "",
        "_Generated by `build/build_notebooklm.py` from `problem_sets/1tort_solution.org` — edit the org, not this file._",
    ]
    seen = set()
    for k in _FB_ORDER:
        qn = k[0]
        if qn not in seen:
            seen.add(qn)
            a += ["", "---", "", f"## {_FB_QHEADER[qn]}"]
            b += ["", "---", "", f"## {_FB_QHEADER[qn]}"]
        a += ["", f"### {_FB_QTITLE[k]}", "", f"*{_FB_QCONTEXT[k]}*", "", box_md[k]]
        b += ["", f"### {_FB_QTITLE[k]}", "", f"*{_FB_QCONTEXT[k]}*", "",
              "**What a good answer includes.**", "", box_md[k],
              "", "**Example solution.**", "", sol_md[k]]

    FEEDBACK_DIR.mkdir(parents=True, exist_ok=True)
    (FEEDBACK_DIR / "ps1_good_answer.md").write_text("\n".join(a) + "\n")
    (FEEDBACK_DIR / "ps1_good_answer_with_solutions.md").write_text("\n".join(b) + "\n")
    print(f"  · feedback sources → {FEEDBACK_DIR.relative_to(ROOT)}/ "
          "(ps1_good_answer.md + ps1_good_answer_with_solutions.md)")


def _content_sig(inputs):
    """Order-independent content hash of source files/dirs. Uses file CONTENTS,
    never mtime — `git checkout` resets mtimes in CI, so an mtime-based check
    would see everything as changed on every run and never skip anything."""
    items = []
    for p in inputs:
        pp = pathlib.Path(p)
        if pp.is_dir():
            for f in sorted(pp.rglob("*")):
                if f.is_file():
                    items.append((str(f), f.read_bytes()))
        elif pp.is_file():
            items.append((str(pp), pp.read_bytes()))
        else:
            items.append((str(pp), b"<missing>"))
    h = hashlib.sha256()
    for name, data in sorted(items):
        h.update(name.encode()); h.update(b"\0")
        h.update(hashlib.sha256(data).digest())
    return h.hexdigest()


def _git_last_date(paths):
    """Most recent git commit date (YYYY-MM-DD) touching any of `paths` — i.e. when
    an output's SOURCE material last actually changed. This is what the index's
    "Updated" column shows, so students can tell which NotebookLM sources to
    re-download. Derived from git (not file mtime, which `git checkout` resets in
    CI, nor the output bytes, which the PDFs scramble every build). Requires full
    history — CI checks out with fetch-depth: 0. Returns "" if git is unavailable
    or the paths are untracked, so the caller can fall back to the build date."""
    rels = []
    for p in paths:
        try:
            rels.append(str(pathlib.Path(p).resolve().relative_to(ROOT)))
        except ValueError:
            rels.append(str(p))
    try:
        res = subprocess.run(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", *rels],
            capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


class _Incr:
    """Incremental-build manifest: skip regenerating an output when its source
    inputs are byte-identical to the last build (stored in .build_manifest.json
    inside the output dir, which the CI warm-cache carries between runs). Only
    the two expensive outputs — the Chromium book PDF and the per-deck annotated
    PDFs — are guarded; the markdown steps are cheap and always rerun.

    Safety: a global `salt` = this script's own hash is folded into every
    signature, so editing build_notebooklm.py (e.g. the print-CSS/expand-JS or
    render flags) rebuilds everything. Set NBLM_NO_INCREMENTAL=1 to force a full
    clean rebuild. (annotate_slides.py — the deck renderer — is folded into each
    annotated-deck signature at the call site, so editing it self-invalidates
    those PDFs without touching the book or a manual cache-key bump.)"""

    def __init__(self, out):
        self.enabled = os.environ.get("NBLM_NO_INCREMENTAL") != "1"
        self.mpath = pathlib.Path(out) / ".build_manifest.json"
        self.salt = _content_sig([pathlib.Path(__file__)])
        try:
            self.old = json.loads(self.mpath.read_text()) if self.enabled else {}
        except Exception:
            self.old = {}
        self.new = {}

    def fresh(self, output, inputs, extra=""):
        """True if `output` already exists and its inputs are unchanged since the
        last build. Records this run's signature either way, so call it for every
        guarded output (even on the rebuild path)."""
        out = pathlib.Path(output)
        sig = "|".join((_content_sig(inputs), self.salt,
                        hashlib.sha256(extra.encode()).hexdigest()))
        self.new[out.name] = sig
        return self.enabled and out.is_file() and self.old.get(out.name) == sig

    def commit(self, produced_names):
        """Prune stale output files no longer produced, then persist the manifest."""
        keep = set(produced_names) | {self.mpath.name, "index.html",
                                      "notebooklm_sources.zip"}
        for f in self.mpath.parent.iterdir():
            if f.is_file() and f.name not in keep:
                f.unlink()
                print(f"  · pruned stale {f.name}")
        self.mpath.write_text(json.dumps(self.new, indent=0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "build" / "notebooklm_out"),
                    help="output folder (default build/notebooklm_out; "
                         "use _site/notebooklm when writing into the site)")
    args = ap.parse_args()

    out = pathlib.Path(args.out)
    # Incremental by default: KEEP any existing outputs (the CI warm-cache
    # restores them here) and regenerate only what changed. NBLM_NO_INCREMENTAL=1
    # forces a clean full rebuild.
    if os.environ.get("NBLM_NO_INCREMENTAL") == "1" and out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    INCR = _Incr(out)

    # Per-file "last updated" dates for the index, from the git history of each
    # output's SOURCE file(s) — the real date the material last changed, not this
    # build's date. Falls back to today only when git can't answer (untracked
    # source, or git unavailable).
    date_of = {}
    build_date = datetime.date.today().isoformat()

    # (filename, label, group) tuples actually produced, for the index + zip.
    # group is "core" (static materials) or "lecture" (per-lecture, added over term).
    produced = []

    def note(fname, label, group="core", date_sources=None):
        produced.append((fname, label, group))
        date_of[fname] = (_git_last_date(date_sources) if date_sources else "") \
            or build_date

    # 1) Course book (full, includes expanded) -> a single PDF.
    #    Why PDF, not markdown: NotebookLM anchors a citation in a PDF by PAGE and
    #    "View source" scrolls there reliably regardless of length; the same
    #    content as one long markdown/text source does NOT scroll (its cite→source
    #    jump silently fails — verified 2026-08-18 on the Norwegian course's twin generator:
    #    a 55-page book PDF jumps to the right page, while the whole book as one
    #    ~2400-line .md, and even a 566-line single part, does not). A single PDF
    #    is also just one source (vs. ~20 chapter files if we split markdown fine
    #    enough to scroll), which matters under NotebookLM's 50-source cap. The
    #    intermediate markdown is cleaned first (clean_markdown, via org_to_md) so
    #    no pandoc/org scaffolding reaches the PDF.
    # Render the already-built book-html.html with headless Chromium: same
    # content as the site, but it keeps figures and MathJax-rendered math and
    # needs no LaTeX (the old pandoc+xelatex path dropped every image). If the
    # HTML is missing or Chromium is unavailable, fall back to shipping the
    # cleaned markdown so the book is NEVER absent from the sources — scroll-in-
    # source is imperfect on a long .md, but a book that scrolls poorly beats no
    # book at all.
    book_html = ROOT / "book" / "book-html.html"
    book_pdf = out / "book_course.pdf"
    # Key on the book's org SOURCES (not the derived book-html.html, which may
    # carry a volatile export timestamp that would defeat the cache every run).
    book_srcs = sorted((ROOT / "book").rglob("*.org"))
    if book_html.exists() and INCR.fresh(book_pdf, book_srcs):
        note("book_course.pdf", "The course book (all chapters), as a PDF.",
             date_sources=book_srcs)
        print("  · book_course.pdf — unchanged, reused from cache")
    elif book_html.exists() and html_to_pdf(book_html, book_pdf):
        note("book_course.pdf", "The course book (all chapters), as a PDF.",
             date_sources=book_srcs)
    else:
        tmp_book = pathlib.Path(tempfile.mkstemp(suffix=".md")[1])
        if org_to_md(ROOT / "book" / "book-html.org", tmp_book, expand_includes=True):
            shutil.copy(tmp_book, out / "book_course.md")
            note("book_course.md", "The course book (all chapters), in markdown.",
                 date_sources=book_srcs)
            print("  · WARN book PDF unavailable — shipped book_course.md fallback")
        tmp_book.unlink(missing_ok=True)

    # 2) Foundations toolkit -> markdown
    toolkit_org = ROOT / "book" / "foundations" / "foundations_toolkit.org"
    if org_to_md(toolkit_org, out / "guide_foundations_toolkit.md"):
        note("guide_foundations_toolkit.md",
             "The foundations toolkit: the course's analytical frameworks.",
             date_sources=[toolkit_org])

    # 3) Guide files (already markdown) -> guide_<name>.md
    guide_desc = {
        "how_to_use_notebooklm.md": "How to use your Gemini Notebook for this course.",
        "exam_format.md": "The exam format and what good answers look like.",
        "solution_generator_guide.md": "How the AI should produce example solutions.",
        "feedback_guide.md": "How the AI should give feedback on your answers.",
        "notes_on_past_exams.md": "Notes on how to read the past exams.",
    }
    for f in sorted((ROOT / "ai" / "notebooklm").glob("*.md")):
        dst = out / f"guide_{f.name}"
        shutil.copy(f, dst)
        clean_md_file(dst)
        note(dst.name, guide_desc.get(f.name, "Guide file."), date_sources=[f])
        print(f"  · {dst.name} ← ai/notebooklm/{f.name}")

    # 4) Syllabus -> markdown
    syllabus_org = ROOT / "syllabus" / "syllabus.org"
    if org_to_md(syllabus_org, out / "syllabus.md"):
        note("syllabus.md", "The course syllabus.", date_sources=[syllabus_org])

    # 5) Past exams with example solutions (already markdown, public)
    pe = ROOT / "exams" / "past_exams"
    for f in sorted(pe.glob("*.md")):
        shutil.copy(f, out / f.name)
        clean_md_file(out / f.name)
        kind = "example solutions" if "solution" in f.stem else "questions"
        # These are all spring-semester exams. Label them
        # "Spring YYYY exam" so students don't mistake the most recent one for the
        # current (autumn) semester's exam, and drop the doubled "exam exam2026".
        ym = re.search(r"(\d{4})", f.stem)
        year = ym.group(1) if ym else f.stem.replace("_solution", "")
        note(f.name, f"Spring {year} exam — {kind}.", date_sources=[f])
        print(f"  · {f.name} ← exams/past_exams/{f.name}")

    # 5b) One combined PDF per RELEASED problem set — the question + example
    #     solution as selectable text, then the PS's annotated discussion / hint /
    #     solution deck(s) folded in (concat_pdfs). This keeps each PS a single,
    #     per-PS-citable source and holds the whole set well under NotebookLM's
    #     50-source cap (mirrors the Norwegian course's per-øving bundles). A PS is bundled only
    #     once its solution gate has opened — same gating as the site's solution
    #     links. Deck stems folded in are recorded in `consumed_ps_stems` so §6 does
    #     not also emit them standalone.
    build_site, studentsite, annotate_slides, cfg, course, deck_pdfs = load_deck_tools()
    annot_src = pathlib.Path(annotate_slides.__file__) if annotate_slides else None
    consumed_ps_stems = set()
    ps_dir = ROOT / "problem_sets"
    if studentsite is not None:
        today = datetime.date.today()
        # Map each PS code → its released solution href, gated exactly as the live
        # site gates solution visibility (same primitives render_problem_sets uses).
        # Replaces studentsite._ps_assets_map, which the shared renderer no longer
        # provides (its absence silently failed this whole build → the deploy).
        ps_mode = course.get("solutions", {}).get("mode", "by_date")
        assets = {}
        for _s in course.get("sessions", []):
            for _e in studentsite.session_assignments(cfg, course, _s):
                if not _e.get("solution"):
                    continue
                if not studentsite._entry_sol_visible(cfg, _s, _e, ps_mode, today):
                    continue
                _label = _e.get("label", "") or ""
                _code = _label.split("—")[0].strip() if "—" in _label else _label.strip()
                if _code:
                    assets.setdefault(_code, {})["solution"] = _e["solution"]
        # Gather each PS's org sources + deck stems from the sessions.
        byps = {}
        for sess in course.get("sessions", []):
            ps = sess.get("problem_set")
            if not ps:
                continue
            label = ps.get("label", "") or ""
            code = label.split("—")[0].strip() if "—" in label else label.strip()
            if not (code[:2].upper() == "PS" and code[2:].isdigit()):
                continue
            n = int(code[2:])
            info = byps.setdefault(code, {"n": n, "q": None, "sol": None,
                                          "title": label.split("—")[-1].strip(),
                                          "decks": []})

            def _add(stem):
                if stem not in info["decks"]:
                    info["decks"].append(stem)
            if ps.get("href"):
                info["q"] = pathlib.Path(ps["href"]).stem
            if ps.get("slides"):
                _add(pathlib.Path(ps["slides"]).stem)
            sol = sess.get("solution") or {}
            if sol.get("href"):
                info["sol"] = pathlib.Path(sol["href"]).stem
            if sol.get("slides"):
                _add(pathlib.Path(sol["slides"]).stem)
            for ex in sess.get("slides_extra", []):
                h = ex.get("href")
                if h and (pathlib.Path(h).stem == f"ps{n}"
                          or pathlib.Path(h).stem.startswith(f"ps{n}_")):
                    _add(pathlib.Path(h).stem)

        # Second pass: per-question HINT decks (ps{n}_q*) usually sit on the lecture
        # where that question is discussed — a session with NO problem_set of its own,
        # which the pass above skips. Sweep every session's decks and attribute any
        # ps{n}_* / ps{n} deck to PS{n} so it folds into the bundle (not standalone).
        for sess in course.get("sessions", []):
            cands = [sess.get("slides")] + [ex.get("href")
                                            for ex in sess.get("slides_extra", [])]
            for h in cands:
                if not h:
                    continue
                st = pathlib.Path(h).stem
                m = re.match(r"ps(\d+)(?:_|$)", st)
                if not m:
                    continue
                c = f"PS{int(m.group(1))}"
                if c in byps and st not in byps[c]["decks"]:
                    byps[c]["decks"].append(st)

        for code in sorted(byps, key=lambda c: byps[c]["n"]):
            info = byps[code]
            n = info["n"]
            # Gate: bundle only once the solution is released (assets carries the
            # solution href exactly when the site would surface it).
            if not (assets.get(code) or {}).get("solution"):
                continue
            q_org = ps_dir / f"{info['q']}.org" if info["q"] else None
            sol_org = ps_dir / f"{info['sol']}.org" if info["sol"] else None
            if not ((q_org and q_org.is_file()) or (sol_org and sol_org.is_file())):
                continue
            # Bundle filename from the PS's topic label, not the numbered org stem,
            # so it reads "ps3_corporations.pdf" rather than "ps3_3corpgov.pdf".
            slug = re.sub(r"[^a-z0-9]+", "_", info["title"].lower()).strip("_") or code.lower()
            base = f"ps{n}_{slug}"
            label = f"Problem Set {n} — {info['title']}"

            # Fold candidates: this PS's decks that have a slides PDF. Mark EVERY
            # such stem consumed (so §6 never emits it standalone) and read its
            # merged transcript for annotation + the incremental signature.
            fold = []   # (stem, pdf_src, texts|None)
            for stem in info["decks"]:
                src = deck_pdfs.get(stem)
                if not src:
                    continue
                pdf_src = ROOT / str(src)
                if not pdf_src.is_file():
                    continue
                consumed_ps_stems.add(stem)
                entries, covered = studentsite.deck_merged_transcript(cfg, stem)
                texts = [e["text"] for e in entries] if covered else None
                fold.append((stem, pdf_src, texts))

            bundle_pdf = out / f"{base}.pdf"
            desc = f"{label} — questions + example solutions" + (" + decks" if fold else "") + "."
            # Incremental signature: org sources + each folded deck's slides PDF
            # (+ the renderer when any transcript is folded), with the merged
            # transcript TEXT as `extra` so transcript/coverage edits invalidate.
            sig_inputs = [p for p in (q_org, sol_org) if p] + [pf for _, pf, _ in fold]
            if annot_src and any(t for _, _, t in fold):
                sig_inputs.append(annot_src)
            sig_extra = "\n\f\n".join(
                "\n\f\n".join(t or "" for t in (texts or [])) for _, _, texts in fold)
            date_srcs = [p for p in (q_org, sol_org) if p] + [pf for _, pf, _ in fold]
            if INCR.fresh(bundle_pdf, sig_inputs, extra=sig_extra):
                note(f"{base}.pdf", desc, date_sources=date_srcs)
                print(f"  · {base}.pdf reused (unchanged)")
                continue

            # a) question + solution -> one combined markdown -> text PDF
            sections = []
            if q_org and q_org.is_file():
                tmp_q = pathlib.Path(tempfile.mkstemp(suffix=".md")[1])
                if org_to_md(q_org, tmp_q):
                    sections.append(f"# {label} — questions\n\n"
                                    + tmp_q.read_text(encoding="utf-8"))
                tmp_q.unlink(missing_ok=True)
            if sol_org and sol_org.is_file():
                # Label the goodanswer box vs. the worked answer (pandoc drops the
                # #+begin_goodanswer styling, so without this they read unlabeled).
                labeled = (sol_org.read_text()
                           .replace("#+begin_goodanswer\n", "*What a good answer includes.*\n\n")
                           .replace("#+end_goodanswer\n", "\n*Example solution.*\n\n"))
                tmp_src = pathlib.Path(tempfile.mkstemp(suffix=".org")[1])
                tmp_src.write_text(labeled)
                tmp_s = pathlib.Path(tempfile.mkstemp(suffix=".md")[1])
                if run(["pandoc", str(tmp_src), "-f", "org", "-t", "markdown",
                        "--wrap=none", "-o", str(tmp_s)]):
                    clean_md_file(tmp_s)
                    sections.append(f"# {label} — example solutions\n\n"
                                    + tmp_s.read_text(encoding="utf-8"))
                tmp_src.unlink(missing_ok=True)
                tmp_s.unlink(missing_ok=True)
            if not sections:
                continue
            tmp_c = pathlib.Path(tempfile.mkstemp(suffix=".md")[1])
            tmp_c.write_text("\n\n".join(sections), encoding="utf-8")
            parts, text_pdf = [], pathlib.Path(tempfile.mkstemp(suffix=".pdf")[1])
            if md_to_pdf(tmp_c, text_pdf, title=label):
                parts.append(text_pdf)
            tmp_c.unlink(missing_ok=True)
            if not parts:
                print(f"  · WARN {base}: text PDF failed — bundle skipped")
                text_pdf.unlink(missing_ok=True)
                continue

            # b) fold in each deck: annotated where a transcript exists, else bare slides.
            deck_tmps = []
            for stem, pdf_src, texts in fold:
                if texts:
                    deck_pdf = pathlib.Path(tempfile.mkstemp(suffix=".pdf")[1])
                    try:
                        annotate_slides.build_from_texts(str(pdf_src), texts,
                                                         str(deck_pdf), dpi=130)
                        parts.append(deck_pdf); deck_tmps.append(deck_pdf)
                        print(f"  · {base}.pdf ⊕ {stem} (annotated deck)")
                    except Exception as e:
                        print(f"  · WARN deck {stem} for {base} failed: {e}")
                        deck_pdf.unlink(missing_ok=True)
                else:
                    parts.append(pdf_src)   # bare slides (no transcript yet)
                    print(f"  · {base}.pdf ⊕ {stem} (slides only — no transcript yet)")

            # c) concatenate text + decks into one per-PS source PDF.
            if concat_pdfs(parts, bundle_pdf):
                note(f"{base}.pdf", desc, date_sources=date_srcs)
                print(f"  · {base}.pdf ← {len(parts)} part(s)")
            for p in [text_pdf, *deck_tmps]:
                pathlib.Path(p).unlink(missing_ok=True)

    # 5c) Feedback-notebook sources (committed repo files, NOT part of `out`;
    #     see generate_ps1_feedback_sources for why).
    generate_ps1_feedback_sources()

    # 6) Per-DECK lecture materials, GENERATED at build time. The OUTPUT unit is
    #    the deck (topic), not the recording: for each deck with any transcript we
    #    build <deckstem>_annotated.pdf from the deck's slides PDF + the transcript
    #    merged across ALL recordings that taught it (studentsite.deck_merged_
    #    transcript). It shows every deck slide — transcript on the parts taught so
    #    far, a blank note on the rest. Decks whose slides PDF exists but that have
    #    no transcript yet ship the bare <deckstem>_slides.pdf. This replaces
    #    shipping the raw transcript .md and slide PDFs separately. Nothing is
    #    committed; regenerated on every build. The deck⇄slidesPDF map and course
    #    config are reused from the sibling build_site.py (DECK_PDF_SOURCES / CFG),
    #    loaded once in §5b (load_deck_tools). Decks already folded into a per-PS
    #    bundle (consumed_ps_stems) are skipped here so they never ship twice.
    if studentsite is not None:
        ordered, seen = [], set()
        for sess in course.get("sessions", []):
            # primary `slides` AND `slides_extra`: a multi-deck lecture (one
            # recording spanning several decks) must turn every deck it taught
            # into a NotebookLM source, not just the primary one.
            decks = [sess.get("slides")]
            decks += [ex.get("href") for ex in sess.get("slides_extra", [])]
            for sl in decks:
                if not sl:
                    continue
                stem = pathlib.Path(sl).stem
                if (stem in deck_pdfs and stem not in seen
                        and stem not in consumed_ps_stems):
                    seen.add(stem)
                    ordered.append((stem, sess))
        # Each lecture source is labelled by the deck's OWN title — its first-slide
        # <h1>, e.g. "Tort Law: Strict Liability" — short and deck-specific, not the
        # broad session title or the old "{topic}/{stem}: slides + transcript …"
        # boilerplate. The intro deck opens on the course-title slide, so override it.
        DECK_LABEL_OVERRIDE = {"intro": "Introduction"}
        for stem, sess in ordered:
            pdf_src = ROOT / str(deck_pdfs[stem])
            if not pdf_src.is_file():
                print(f"  · WARN deck {stem}: missing slides PDF {pdf_src}")
                continue
            entries, covered = studentsite.deck_merged_transcript(cfg, stem)
            desc = (DECK_LABEL_OVERRIDE.get(stem)
                    or studentsite._deck_title(cfg, stem)
                    or (sess.get("title") or stem).split(":")[0].split("—")[0].strip())
            if covered:
                texts = [e["text"] for e in entries]
                out_pdf = out / f"{stem}_annotated.pdf"
                # inputs: the slides PDF + the merged transcript text (captures
                # transcript edits and coverage/config changes to this deck).
                deck_extra = "\n\f\n".join(t or "" for t in texts)
                if INCR.fresh(out_pdf, [pdf_src, annot_src], extra=deck_extra):
                    note(f"{stem}_annotated.pdf", desc, group="lecture",
                         date_sources=[pdf_src])
                    print(f"  · {stem}_annotated.pdf — unchanged, reused from cache")
                    continue
                try:
                    n_pages = annotate_slides.build_from_texts(
                        str(pdf_src), texts, str(out_pdf), dpi=130)
                    note(f"{stem}_annotated.pdf", desc, group="lecture",
                         date_sources=[pdf_src])
                    print(f"  · {stem}_annotated.pdf ← {pdf_src.name} "
                          f"({n_pages} pages, transcript merged in)")
                except Exception as e:
                    print(f"  · WARN annotated PDF for {stem} failed: {e}")
            else:
                slides_pdf = out / f"{stem}_slides.pdf"
                if not INCR.fresh(slides_pdf, [pdf_src]):
                    shutil.copy(pdf_src, slides_pdf)
                note(f"{stem}_slides.pdf", desc, group="lecture",
                     date_sources=[pdf_src])
                print(f"  · {stem}_slides.pdf ← {pdf_src.name} (slides only)")

    if not produced:
        print("✗ no NotebookLM sources produced (missing tools/inputs?)")
        return 1

    # Persist the incremental manifest and prune any outputs no longer produced
    # (e.g. a deck removed from the schedule) before zipping/indexing.
    INCR.commit([fname for fname, _, _ in produced])

    # Which files are the GREEN_LATEST most-recently-updated, to flag on the index.
    # Ties are broken by filename so the set is deterministic.
    green = {f for f, _ in sorted(((f, date_of.get(f, build_date))
                                   for f, _, _ in produced),
                                  key=lambda kv: (kv[1], kv[0]),
                                  reverse=True)[:GREEN_LATEST]}

    # 7) "Download all" zip for first-time setup
    zip_name = "notebooklm_sources.zip"
    zip_path = out / zip_name
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for fname, _, _ in produced:
            z.write(out / fname, fname)
    # GitHub hard-rejects any file > 100 MB on the gh-pages push, failing the ENTIRE
    # site deploy. The zip is only a first-time convenience — the individual
    # stably-named files are the real mechanism (NotebookLM de-dups by filename).
    # Drop the zip if it would break the push, and fall back to individual downloads.
    GH_MAX = 95 * 1024 * 1024
    zsize = zip_path.stat().st_size
    if zsize > GH_MAX:
        zip_path.unlink()
        zip_name = None
        print(f"  · notebooklm_sources.zip SKIPPED — aggregate {zsize/1e6:.0f} MB exceeds "
              f"GitHub's 100 MB limit; shipping {len(produced)} individual files only")
    else:
        print(f"  · notebooklm_sources.zip ← {len(produced)} files ({zsize/1e6:.0f} MB)")

    # 8) index.html
    (out / "index.html").write_text(
        render_index(produced, zip_name, date_of, green), encoding="utf-8")
    print(f"✓ NotebookLM sources → {out}  ({len(produced)} files)")
    return 0


def render_index(produced, zip_name, date_of=None, green=None):
    date_of = date_of or {}
    green = green or set()

    def rows(group):
        items = [(f, label) for f, label, g in produced if g == group]
        if not items:
            return ""
        # Newest first (tie-break by filename) so recently-changed files surface.
        items.sort(key=lambda t: (date_of.get(t[0], ""), t[0]), reverse=True)
        out_rows = []
        for f, label in items:
            cls = ' class="new"' if f in green else ""
            date = date_of.get(f, "")
            badge = ' <span class="badge">updated</span>' if f in green else ""
            out_rows.append(
                f'    <tr{cls}><td><a href="{html.escape(f)}" download>'
                f'{html.escape(f)}</a>{badge}</td>'
                f'<td class="date">{html.escape(date)}</td>'
                f'<td>{html.escape(label)}</td></tr>'
            )
        return "\n".join(out_rows)

    def table(group):
        body = rows(group)
        if not body:
            return ""
        return (
            '<table>\n<thead><tr><th>File</th><th>Updated</th>'
            '<th>Description</th></tr></thead>\n<tbody>\n'
            f"{body}\n</tbody>\n</table>"
        )

    core_rows = table("core")
    lecture_rows = table("lecture")
    lecture_section = (
        lecture_rows
        if lecture_rows else
        "<p>None yet — each lecture's transcript (and, later, its slides) will be "
        "added here through the term. After a lecture, download just the newly "
        "added file and add it to your notebook.</p>"
    )
    if zip_name:
        firstrun = (
            "<h2>First-time setup</h2>\n"
            "<p>Download everything and add all the files to a new notebook:</p>\n"
            f'<a class="zip" href="{html.escape(zip_name)}" download>⬇ Download all (zip)</a>'
        )
    else:
        firstrun = (
            "<h2>First-time setup</h2>\n"
            "<p>Download <strong>all the files below</strong> and add them to a new "
            "notebook. (The bundle zip is omitted because it grew too large for the "
            "site — download the individual files instead.)</p>"
        )
    green_n = len(green)
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Gemini Notebook source files</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font-family: system-ui, sans-serif; line-height: 1.55; max-width: 46rem;
         margin: 2rem auto; padding: 0 1.1rem; }}
  h1 {{ font-size: 1.5rem; }} h2 {{ font-size: 1.15rem; margin-top: 2rem; }}
  .zip {{ display: inline-block; margin: .6rem 0 1rem; padding: .55rem .9rem;
         border: 1px solid currentColor; border-radius: 8px; text-decoration: none;
         font-weight: 600; }}
  ul {{ padding-left: 1.2rem; }} li {{ margin: .3rem 0; }}
  .note {{ background: rgba(127,127,127,.12); border-radius: 8px; padding: .8rem 1rem; }}
  code {{ background: rgba(127,127,127,.18); padding: .05em .35em; border-radius: 5px; }}
  table {{ border-collapse: collapse; width: 100%; margin: .4rem 0 1rem; }}
  th, td {{ text-align: left; padding: .4rem .6rem; border-bottom: 1px solid rgba(127,127,127,.25);
            vertical-align: top; }}
  th {{ font-size: .8rem; text-transform: uppercase; letter-spacing: .03em; opacity: .7; }}
  td.date {{ white-space: nowrap; font-variant-numeric: tabular-nums; opacity: .8; }}
  tr.new {{ background: rgba(46,160,67,.14); }}
  tr.new td {{ border-bottom-color: rgba(46,160,67,.35); }}
  .badge {{ display: inline-block; margin-left: .4rem; padding: .02em .4em; border-radius: 6px;
            font-size: .68rem; font-weight: 700; text-transform: uppercase; letter-spacing: .03em;
            background: rgba(46,160,67,.9); color: #fff; vertical-align: middle; }}
  .legend {{ font-size: .9rem; opacity: .85; }}
  .legend .swatch {{ display: inline-block; width: .8em; height: .8em; border-radius: 3px;
            background: rgba(46,160,67,.5); vertical-align: middle; margin-right: .25em; }}
</style></head><body>
<h1>Gemini Notebook source files</h1>
<p>These are the files to upload to your own Gemini Notebook for this course. See the
<a href="../book.html#using-ai">Using Gemini Notebook</a> chapter of the course book
for how to set it up.</p>

{firstrun}

<h2>Updating later</h2>
<div class="note">
Gemini Notebook does <strong>not</strong> replace a source that already has the same
name. So after your first upload, download only the file(s) whose
<strong>Updated</strong> date is newer than when you last synced, and add those —
don't re-upload the whole zip, or you'll get duplicates. The
<span class="legend"><span class="swatch"></span>green</span> rows are the {green_n}
most recently updated.
</div>

<h2>Core materials (individual files)</h2>
{core_rows}

<h2>Lecture transcripts &amp; slides</h2>
{lecture_section}
</body></html>
"""


if __name__ == "__main__":
    sys.exit(main())
