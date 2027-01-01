#!/usr/bin/env python3
"""
Build the student-facing course site (weekly roadmap hub) from
docs/course.json.

    python build/build_site.py            # write docs/index.html (fast preview)
    python build/build_site.py --assemble _site   # full publishable site (CI)
    python build/build_site.py --as-of 2026-09-30 # pin "today" for solution gating

Thin entry point: the rendering lives in the SHARED builder `studentsite.py`,
vendored from `teach/build/` (source of truth — edit there and re-vendor via
`build/vendor.sh`, do not edit the local copy). This file only supplies the course's
config. See docs/README.md.
"""
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studentsite  # noqa: E402  (vendored sibling)

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Downloadable slide PDFs, mapping each committed source PDF (shared with the
# NotebookLM build) to its deck's own download name. Inverted into the deck→PDF
# map the reading page + NotebookLM build render slides from.
DECK_PDFS = {
    "ai/notebooklm/published/intro.pdf": "intro.pdf",
    "ai/notebooklm/published/wirecard.pdf": "wirecard.pdf",
    "ai/notebooklm/published/why_criminal_law.pdf": "why_criminal_law.pdf",
    "ai/notebooklm/published/nonlegal_punishment.pdf": "nonlegal_punishment.pdf",
    "ai/notebooklm/published/auditing.pdf": "auditing.pdf",
    "ai/notebooklm/published/tort.pdf": "tort.pdf",
    # Lecture 6 (2026-09-24) multi-deck lecture: PS1 solutions walk-through,
    # the contracts case, and the limits-of-private-ordering (rent) material.
    # Registered so their reading pages + PDFs generate and the lec06 transcript aligns.
    "ai/notebooklm/published/ps1_solution.pdf": "ps1_solution.pdf",
    "ai/notebooklm/published/contracts.pdf": "contracts.pdf",
    "ai/notebooklm/published/limits_private_ordering.pdf": "limits_private_ordering.pdf",
    # Lecture 7 (2026-10-01): finished ch.14 (limits_private_ordering, carried
    # over from lec06) and opened ch.15 (clauses — the Hæhre defect-liability case).
    "ai/notebooklm/published/clauses.pdf": "clauses.pdf",
    # Lecture 9 (2026-10-15) multi-deck lecture: finished ch.15 (clauses — the
    # economic interpretation of contracts + the risks poll + summary), discussed
    # Problem Set 2 (ps2 — ArcticAI & NordVentures), and opened ch.17 (corp-gov —
    # why corporations exist). Registered so their reading pages + PDFs generate
    # and the lec09 transcript aligns.
    "ai/notebooklm/published/ps2.pdf": "ps2.pdf",
    "ai/notebooklm/published/corp-gov.pdf": "corp-gov.pdf",
    # Lecture 11 (2026-10-29) multi-deck lecture: finished ch.17 (corp-gov slides
    # 20-24 — transferable shares → choosing a form) and opened ch.18 (controlling-owner —
    # the controlling owner: the Fredriksen / Frontline / SFL minority-protection
    # story). Registered so controlling-owner's reading page + PDF generate and the lec11
    # transcript aligns.
    "ai/notebooklm/published/controlling-owner.pdf": "controlling-owner.pdf",
    # Lecture 5 (2026-09-17): the negligence half of tort law (ch.12 — negligence:
    # why we use a negligence standard rather than strict liability, the Hand formula,
    # the EY/Wirecard courtroom arguments), plus the start of the McDonald's coffee
    # problem-set question (ps1_q3 — hints only). Registered (back-filled) so their
    # reading pages + PDFs generate and the lec05 transcript aligns.
    "ai/notebooklm/published/negligence.pdf": "negligence.pdf",
    "ai/notebooklm/published/ps1_q3.pdf": "ps1_q3.pdf",
    # Lecture 12 (2026-11-05) multi-deck lecture: ch.19 (debt-and-distress — debt &
    # distress: the Seadrill shareholder-vs-creditor / gambling-for-resurrection
    # case) and the Problem Set 3 discussion (ps3 — corporate governance / pre-emption,
    # hints only). Registered so their reading pages + PDFs generate and the lec12
    # transcript aligns.
    "ai/notebooklm/published/debt-and-distress.pdf": "debt-and-distress.pdf",
    "ai/notebooklm/published/ps3.pdf": "ps3.pdf",
    # Lecture 13 (2026-11-12) multi-deck lecture — the final topic: ch.20 & ch.8
    # (competition — the redesigned Art-101 deck: the NCC/Veidekke asphalt cartel,
    # the joint taxi bid + gravel-pit sales desk, market power, the §101(3)
    # efficiency exemption and the Ford/VW car joint venture) and the Problem Set 4
    # discussion (ps4 — booking-platform price-parity + Tine/Rema shelf space, hints
    # only). Registered so their reading pages + PDFs generate and the lec13
    # transcript aligns.
    "ai/notebooklm/published/competition.pdf": "competition.pdf",
    "ai/notebooklm/published/ps4.pdf": "ps4.pdf",
    # Lecture 14 (2026-11-16) multi-deck review session: the gated PS3 solutions
    # walk-through (ps3_solution — corporate governance: separate company, directed
    # share issue / pre-emption, mandatory repair offering, the distressed-airline
    # conversion trigger / gambling-for-resurrection) and the whole-course review
    # (review — the end-to-end recap from efficiency/CBA through tort, contracts,
    # corporate governance and competition, closing on the exam guidelines).
    # Registered so their reading pages + PDFs generate and the lec14 transcript aligns.
    "ai/notebooklm/published/ps3_solution.pdf": "ps3_solution.pdf",
    "ai/notebooklm/published/review.pdf": "review.pdf",
    # Lecture 15 (2026-11-19) — the FINAL session, multi-deck: the gated PS4
    # solutions walk-through (ps4_solution — competition: the Booking.com
    # price-parity clauses A/B and the Tine/Synnøve-Finden shelf-space payment)
    # and the AI-for-exam-prep meta-session (ai_exam_prep — generating practice
    # questions with NotebookLM, assessing its feedback on synthetic A/B/C answers,
    # and a full generated example solution). A one-slide course_evaluation deck
    # was also shown (no narration → blank reading page). Registered so their
    # reading pages + PDFs generate and the lec15 transcript aligns.
    "ai/notebooklm/published/ps4_solution.pdf": "ps4_solution.pdf",
    "ai/notebooklm/published/ai_exam_prep.pdf": "ai_exam_prep.pdf",
    "ai/notebooklm/published/course_evaluation.pdf": "course_evaluation.pdf",
}
DECK_PDF_SOURCES = {pathlib.Path(name).stem: src for src, name in DECK_PDFS.items()}

# Ordered deck → book-chapter crosswalk for the homepage "Decks, transcripts &
# readings" table (studentsite.render_deck_table). One row per substantive lecture
# deck, in teaching order; problem-set, solution and course-evaluation decks are
# intentionally excluded (PS/solution decks live on problem-sets.html).
#   (stem, label, [chapters])
# label  — "" means use the deck's own title slide (<h1>); a non-empty string is an
#          explicit override (e.g. the intro deck, whose title slide is the broad
#          course title rather than a topic name).
# chapters — the deck's reading. Only the PRIMARY (first) entry is shown on the slides
#          page, to keep the list compact; list the main chapter first and drop
#          secondary re-reads. An entry is a book file-prefix number (→ whole chapter,
#          resolved to title + anchor at build time) or a dict {label, anchor, tip}
#          for a section-level reading (e.g. Ch. 11.10 → "why-not-private-lawsuits").
#          [] = no single chapter (e.g. the whole-course review → "Whole course").
# KEEP IN SYNC when a deck is added or a chapter is renumbered.
DECK_INDEX = [
    ("intro",                  "Introduction", ["4"]),
    ("wirecard",               "",             ["11"]),
    ("why_criminal_law",       "Tort Law vs Criminal Law",
                                               [{"label": "Ch. 11.10", "anchor": "why-not-private-lawsuits",
                                                 "tip": "Why not rely on private lawsuits?"}]),
    ("nonlegal_punishment",    "",             ["10"]),
    ("auditing",               "",             ["9"]),
    ("tort",                   "",             ["12"]),
    ("negligence",             "",             ["12"]),
    ("contracts",              "",             ["13"]),
    ("limits_private_ordering","Limits to private ordering", ["14"]),
    ("clauses",                "",             ["15"]),
    ("corp-gov",               "",             ["16"]),
    ("controlling-owner",      "",             ["17"]),
    ("debt-and-distress",      "",             ["18"]),
    ("competition",            "",             ["19"]),
    ("review",                 "",             []),
    ("ai_exam_prep",           "",             ["3"]),
]

# ---- Branding / open-access mode (defined before CFG, which needs PUBLIC) --
# The published repo is open-access and CODE-FREE. The institutional code + branded
# title live ONLY in build/branding.local.json (gitignored, not in the public repo).
# Present (Henrik's branded teaching build) -> _brand_site() injects them AND the full
# course hub is built. Absent (what CI publishes) -> neutral, code-free, and the site
# is book + slides only. So one switch drives both branding and page-shape.
def _load_branding():
    """Optional institutional branding for a teaching build; absent from the public repo.
    Returns {code, code_spaced, course_title, goatcounter?} or None (neutral)."""
    p = ROOT / "build" / "branding.local.json"
    if not p.exists():
        return None
    import json as _json
    b = _json.loads(p.read_text(encoding="utf-8"))
    b.setdefault("code_spaced", b["code"])
    return b


BRANDING = _load_branding()
PUBLIC = BRANDING is None   # open-access book+slides unless a branded teaching build

# This course's layout happens to be the studentsite defaults; kept explicit so the
# config is self-documenting and robust to future default changes.
CFG = studentsite.Cfg(
    ROOT,
    docs=ROOT / "docs",
    slides_src=ROOT / "slides" / "reveal",
    # Lecture transcripts: slide-aligned markdown for the in-deck "Show transcript"
    # toggle and the per-lecture reading page (see the transcript skill).
    transcripts_dir=ROOT / "ai" / "notebooklm" / "published",
    transcript_glob="*_lec*.md",
    deck_pdfs=DECK_PDF_SOURCES,
    deck_index=DECK_INDEX,
    # Slides: the deck file is withheld until its session date (the daily CI rebuild
    # publishes it the lecture morning), and the "Slides" button stays dashed until
    # slide_release, when a client-side clock flips it to a live link — reliable to
    # the minute with no lecture-time cron. 11:45 = 15 min before the 12:00 lecture.
    gate_slides=True,
    slide_release="11:45",   # button-reveal time, 15 min before the 12:00 Thursday lecture (Europe/Oslo)
    past_exams=ROOT / "exams" / "past_exams",
    problem_sets=ROOT / "problem_sets",
    syllabus_src=ROOT / "syllabus" / "syllabus.org",
    book_html=ROOT / "book" / "book-html.html",
    book_css=ROOT / "book" / "style.css",
    # No legacy mirror: the book is built here in CI (Emacs) and, if that build
    # ever fails, the Textbook link 404s until the next build rather than silently
    # serving a frozen copy. (The old ~/hsigstad.github.io/book.html deploy is gone.)
    legacy_book="",
    legacy_book_css="",
    past_exam_glob="exam20*.md",
    ps_href_prefix="problem-sets/",
    ps_out_dir="problem-sets",
    # Open-access build (no build/branding.local.json, i.e. PUBLIC): a book + slides
    # + transcripts site, not a course hub. Landing redirects to the book; exam
    # logistics, the emneplan, the weekly roadmap/runbook and the assignment pages all
    # move to Canvas (the .org assignment sources stay in the repo, just unrendered).
    # A branded teaching build keeps the full hub. See studentsite.Cfg for each toggle.
    **({"landing": "book_toc", "show_exams": False, "show_syllabus": False,
        "show_assignments": False, "show_runbook": False}
       if PUBLIC else {}),
)

# Label on the "download slides" button injected into a deck's title slide.
DECK_DOWNLOAD_LABEL = "⬇ Download slides (PDF)"


def _inject_download_button(deck_html, pdf_name):
    """Insert the download button before the first </section> (the title slide) of
    the deck at DECK_HTML, pointing at PDF_NAME. Idempotent: skips if the deck
    already carries a pdf-download link, so a hand-authored button (should one ever
    reappear) is never duplicated."""
    text = deck_html.read_text(encoding="utf-8")
    if 'class="pdf-download"' in text:
        return
    close = text.find("</section>")
    if close == -1:
        return
    button = (
        f'      <a class="pdf-download" href="{pdf_name}" download\n'
        f'         style="display:inline-block;margin-top:1.2em;font-size:0.5em;opacity:0.8;\n'
        f'                text-decoration:none;border:1px solid currentColor;border-radius:8px;\n'
        f'                padding:0.35em 0.9em">{DECK_DOWNLOAD_LABEL}</a>\n'
    )
    deck_html.write_text(text[:close] + button + text[close:], encoding="utf-8")


def _publish_deck_pdfs(assemble_dir):
    """Copy each committed slides PDF next to its deck in the built site and inject
    the "download slides" button into that deck's title slide. Single source of
    truth for the button: it appears for exactly the decks that get a published PDF
    (those registered in DECK_PDFS with the source file present) and is never
    hand-authored in the deck source, so button and PDF can never drift."""
    import shutil
    decks = pathlib.Path(assemble_dir) / "decks"
    for src, name in DECK_PDFS.items():
        srcp = ROOT / src
        deck_html = decks / (pathlib.Path(name).stem + ".html")
        if not deck_html.is_file():
            print(f"  · skip {name} — deck {deck_html.name} not released yet")
            continue
        if srcp.is_file():
            shutil.copy(srcp, decks / name)
            _inject_download_button(deck_html, name)
            print(f"  · decks/{name} ← {src}  (+ download button)")
        else:
            print(f"  · WARN missing {src} — no download PDF for {name}")


# Phone-only "back to the roadmap" button, mirrored from the toolkit (poll.js
# mountHome) for decks that do NOT load poll.js — e.g. solution decks, which skip the
# poll toolkit. A deck is a full-screen reveal page with no app chrome, so without this
# the installed app has no way back to the course home. Idempotent with poll.js via the
# .deck-home guard; styled by theme.css's .deck-home (loaded by every deck).
_DECK_BACK_JS = (
    "<script>(function(w){try{"
    "var narrow=w.matchMedia&&w.matchMedia('(max-width: 820px), (pointer: coarse)').matches;"
    "if(!narrow)return;"
    "if(new URLSearchParams(w.location.search).has('room'))return;"
    "if(w.document.querySelector('.deck-home'))return;"
    "var b=w.document.createElement('button');b.className='deck-home';b.type='button';"
    "b.setAttribute('aria-label',w.DECK_HOME_LABEL||'Tilbake til oversikt');b.innerHTML='\\u2190';"
    "b.addEventListener('click',function(){var r=w.document.referrer;"
    "if(r&&r.indexOf(w.location.origin)===0)w.history.back();"
    "else w.location.href='../index.html';});"
    "w.document.body.appendChild(b);"
    "}catch(e){}})(window);</script>"
)


# transcript.js only DEFINES window.Transcript.deck — the deck must call it once Reveal
# is ready (it self-fetches its JSON and stays silent when there's no coverage). No deck
# ever called it, so the in-deck transcript toggle never appeared; this boots it. mount()
# calls syncToggle() itself, so invoking after 'ready' shows the toggle immediately.
_DECK_TX_BOOT = (
    # English labels for the shared deck chrome (transcript.js + the injected back
    # button default to Norwegian). Set BEFORE transcript.js so mount() reads them,
    # and before _DECK_BACK_JS reads DECK_HOME_LABEL. MST is always English.
    "<script>window.TRANSCRIPT_LABEL='Show transcript';"
    "window.TRANSCRIPT_LABEL_HIDE='Hide transcript';"
    "window.TRANSCRIPT_EMPTY='(This slide has no narration.)';"
    "window.TRANSCRIPT_CLOSE='Close';"
    "window.DECK_HOME_LABEL='Back to overview';</script>\n"
    '<script src="transcript.js"></script>\n'
    "<script>(function(w){function go(){try{w.Transcript&&w.Transcript.deck&&w.Transcript.deck();}catch(e){}}"
    "var R=w.Reveal;"
    "if(R&&R.isReady&&R.isReady())go();"
    "else if(R&&R.on)R.on('ready',go);"
    "else w.addEventListener('load',go);})(window);</script>"
)


def _inject_deck_chrome(assemble_dir):
    """Give every deployed deck the shared chrome it was missing: the in-deck transcript
    toggle (transcript.js + a boot call — self-gating, silent on decks without a transcript
    JSON) and a phone-only back-to-roadmap button. Lecture decks already get the back button
    via poll.js; solution decks (which skip the poll toolkit) get the injected one. All of it
    is idempotent, so a deck that already has a piece is never double-mounted."""
    decks = pathlib.Path(assemble_dir) / "decks"
    if not decks.is_dir():
        return
    n_tx = n_back = 0
    for deck_html in sorted(decks.glob("*.html")):
        text = deck_html.read_text(encoding="utf-8")
        close = text.rfind("</body>")
        if close == -1:
            continue
        add = ""
        if "transcript.js" not in text:
            add += _DECK_TX_BOOT + "\n"
            n_tx += 1
        if "poll.js" not in text and "deck-home" not in text:
            add += _DECK_BACK_JS + "\n"
            n_back += 1
        if add:
            deck_html.write_text(text[:close] + add + text[close:], encoding="utf-8")
    print(f"  · deck chrome ← transcript toggle on {n_tx} deck(s), back button on {n_back}")


def _dedup_slide_credits(assemble_dir):
    """Build output only: when img_strip turned a copyrighted <img> into a captioned
    <figure class="img-omitted"> placeholder, the slide's ORIGINAL standalone credit line
    (<div|p class="src">…</div>) is left behind — duplicating the credit the placeholder
    caption now carries (e.g. "Foto: NTB/Scanpix" shown twice). Drop that standalone credit on
    any slide where its text already appears in a same-slide placeholder caption. Operates on
    the published decks in the assemble dir, never the committed sources, so the teaching build
    (images restored, no placeholders) and teach:img restore-comments are untouched. Scoped to
    leaf <section>s and to exact-substring matches, so a kept image's credit is never removed."""
    decks = pathlib.Path(assemble_dir) / "decks"
    if not decks.is_dir():
        return
    sec_re = re.compile(r'<section\b|</section>')
    stand_re = re.compile(r'[ \t]*<(div|p)\s+class="src"[^>]*>.*?</\1>\n?', re.S)
    cap_re = re.compile(r'<figcaption>(.*?)</figcaption>', re.S)
    strip_tags = lambda s: re.sub(r'<[^>]+>', '', s)
    def _in_comment(s, pos):
        o = s.rfind('<!--', 0, pos)
        return o != -1 and o > s.rfind('-->', 0, pos)
    n_decks = n_creds = 0
    for deck_html in sorted(decks.glob("*.html")):
        html = deck_html.read_text(encoding="utf-8")
        if "img-omitted" not in html:
            continue
        stack, leaves = [], []
        for m in sec_re.finditer(html):          # leaf <section>s (no nested <section>)
            if m.group(0) != "</section>":
                if stack:
                    stack[-1][1] = True
                stack.append([m.start(), False])
            elif stack:
                start, has_child = stack.pop()
                if not has_child:
                    leaves.append((start, m.end()))
        removed = 0
        for start, end in sorted(leaves, reverse=True):   # back-to-front keeps indices valid
            sec = html[start:end]
            if "img-omitted" not in sec:
                continue
            capblob = " ".join(strip_tags(c).strip().lower() for c in cap_re.findall(sec))
            if not capblob:
                continue
            def _drop(mm, _cb=capblob, _sec=sec):
                if _in_comment(_sec, mm.start()):         # never touch a teach:img restore-comment
                    return mm.group(0)
                txt = strip_tags(mm.group(0)).strip().lower()
                key = re.sub(r'^(foto|kilde|source|chart|logo|photo|figur|faksimile|bokomslag)[:\s]*', '', txt)[:30]
                return "" if key and key in _cb else mm.group(0)
            new_sec, k = stand_re.subn(_drop, sec)
            if new_sec != sec:
                removed += sec.count('class="src"') - new_sec.count('class="src"')
                html = html[:start] + new_sec + html[end:]
        if removed:
            deck_html.write_text(html, encoding="utf-8")
            n_decks += 1
            n_creds += removed
    print(f"  · dedup slide credits ← removed {n_creds} duplicate standalone credit(s) across {n_decks} deck(s)")


# ── App book cover (book.html hero) ──────────────────────────────────────────────
# Ported from the Norwegian course so MST matches: a full-screen cover injected into book.html after
# <body>, shown in both the installed app and the web view, gated by a 641px breakpoint.
# Phone (<641): full-bleed portrait cover + serif title; scroll past into the text.
# Wide (≥641): split landing — the whole portrait art on the left, a two-column chapter
# TOC (blue panel) on the right. Art assets live in build/pwa/.
BOOK_COVER_SRC = ROOT / "build" / "pwa" / "book-cover.jpg"             # 3:4, wide landing
BOOK_COVER_PHONE_SRC = ROOT / "build" / "pwa" / "book-cover-phone.jpg" # 2:3, portrait phone
BOOK_COVER_WIDE_SRC = ROOT / "build" / "pwa" / "book-cover-wide.jpg"   # landscape (kept; unused)
BOOK_COVER_TITLE = "Economic Analysis of Law for Business Students"
BOOK_COVER_SUB = "Henrik Sigstad"
_BOOK_COVER_MARKER = "<!-- pwa-book-cover -->"
# Short labels for the wide-cover chapter TOC only (keyed by book anchor) so all 20
# chapters fit two columns without scrolling. Falls back to the full book title when
# unlisted. The book's own chapter titles are unchanged.
BOOK_COVER_TOC_SHORT = {
    "course-and-exam": "Course & Exam",
    "using-ai": "Using AI",
    "what-is-law-and-economics": "What Is L&E?",
    "cba": "Cost–Benefit Analysis",
    "legal-incentives-model": "Legal Incentives",
    "information-verifiability": "Information",
    "limits-private-order": "Limits of Private Order",
    "designing-contracts": "Designing Contracts",
    "why-corporations": "Why Corporations",
}
_BOOK_COVER_BREAK = 641   # px: < → portrait cover; ≥ → wide landing with chapter TOC

# Plain-string CSS (literal braces). Portrait: a full-screen cover page, centred title
# over the calm lower band. Wide (≥break): a full-screen landing — the portrait art on
# the left, a right panel (Contents + chapter TOC) over a blue gradient. Shown on
# book.html in both the installed app and the web view; scroll past (or click a chapter).
_BOOK_COVER_CSS = """
.pwa-book-cover{position:relative;width:100%;height:100svh;min-height:460px;
  overflow:hidden;margin:0 0 10px;background:#0e3b6d}
.bc-toc-panel{display:none}
.bc-figure{position:relative;width:100%;height:100%}
/* container-type lets the title/subtitle size in cqw (% of the cover image's own
   width), so the cover looks identical on a small and a large screen. */
.bc-figure-inner{position:relative;width:100%;height:100%;container-type:inline-size}
.bc-figure-inner img{position:absolute;inset:0;width:100%;height:100%;
  object-fit:cover;object-position:50% 26%;z-index:0}
.pwa-cover-box{position:absolute;left:0;right:0;z-index:2;
  bottom:calc(13% + env(safe-area-inset-bottom));padding:20px 22px 26px;
  text-align:center;color:#fff;background:linear-gradient(to top,
  rgba(10,22,45,.68),rgba(10,22,45,.3) 62%,rgba(10,22,45,0))}
.pwa-cover-title{font-family:"Iowan Old Style","Palatino Linotype",Palatino,
  "Book Antiqua",Georgia,"Times New Roman",serif;
  font-size:7cqw;font-weight:700;line-height:1.08;letter-spacing:-.005em;
  text-wrap:balance;text-shadow:0 2px 16px rgba(0,0,0,.45)}
.pwa-cover-sub{font-size:2.9cqw;font-weight:600;text-transform:uppercase;
  letter-spacing:.14em;opacity:.92;margin-top:1.1cqw;text-shadow:0 1px 8px rgba(0,0,0,.45)}
.bc-toc-head{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif}
@media (min-width:%BREAK%px){
  /* Split landing: chapter TOC on a solid blue panel (right), the WHOLE portrait cover
     on the left with its title overlaid at the lower end (as in the app). The left
     region is sized to the portrait's 2:3 ratio, so the full illustration shows. */
  /* min-height:0 overrides the base 460px so the landing is exactly 100svh — the TOC
     scales to the viewport height (clamps below) rather than overflowing a short laptop. */
  .pwa-book-cover{display:flex;align-items:stretch;min-height:0}
  /* --toc-fs is the single knob for every TOC font; a script (fitTOC in
     _BOOK_COVER_JS) shrinks it from the 1.06rem default until the whole TOC fits
     the panel height, so everything shows on a short laptop with no manual tuning. */
  .bc-toc-panel{--toc-fs:1.06rem;display:flex;flex-direction:column;justify-content:safe center;
    overflow-y:auto;
    /* Panel matched to ELE's narrower sizing (42%/560 vs 46%/640): a narrower Contents
       panel widens the art column, so the centred portrait gets a blue side-margin the
       bottom-left back chip sits in — clear of the illustration instead of grazing it. */
    flex:0 0 clamp(300px,42%,560px);
    padding:clamp(16px,4.5vh,52px) clamp(22px,2.4vw,44px);color:#fff;
    background:linear-gradient(160deg,#1a5fa6,#0e3b6d)}
  /* CONTENTS sits as the first item inside the column flow, so column 2 starts at the
     same height (and the two columns balance evenly). */
  .bc-toc-head{font-size:calc(var(--toc-fs) * 1.18);font-weight:700;text-transform:uppercase;
    letter-spacing:.12em;opacity:.8;margin:0 0 clamp(7px,1.4vh,14px);
    break-after:avoid;break-inside:avoid}
  .bc-figure{flex:1 1 auto;display:flex;align-items:center;justify-content:center;
    background:#0e3b6d;padding:0}
  /* The WHOLE cover (art asset pre-cropped to 3:4, 1024x1365 — its dead empty bottom
     trimmed, leaving a calm band for the title), sized to the screen height on any
     monitor with NO further crop (object-fit:cover + matching aspect == the full image). */
  .bc-figure-inner{width:auto;height:100%;aspect-ratio:3 / 4;max-width:100%;
    box-shadow:0 18px 50px rgba(0,0,0,.4)}
  /* Title sits over that calm lower band, not over the buildings; a light scrim only
     for legibility. */
  .pwa-cover-box{bottom:8%;padding:16px 20px 18px}
  .pwa-cover-toc{columns:2;column-gap:28px}
  /* The TOC is grouped by book Part: a small part header above its chapters; parts
     stay intact across the 2-column split (break-inside:avoid). */
  .bc-part{break-inside:avoid}
  .bc-part-head{font-size:calc(var(--toc-fs) * 0.76);font-weight:700;text-transform:uppercase;
    letter-spacing:.09em;color:#9fc0e8;margin:clamp(7px,1.35vh,16px) 0 clamp(1px,0.4vh,5px)}
  .bc-part:first-child .bc-part-head{margin-top:0}
  .pwa-cover-toc a{display:block;break-inside:avoid;color:#e7eefb;text-decoration:none;
    font-size:calc(var(--toc-fs) * 0.9);line-height:1.2;padding:clamp(3px,0.75vh,6px) 2px;
    border-bottom:1px solid rgba(255,255,255,.12);
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
    transition:color .12s,padding-left .12s}
  .pwa-cover-toc a:hover{color:#fff;padding-left:5px;border-color:rgba(255,255,255,.4)}
  .pwa-cover-toc .bc-n{opacity:.55;margin-right:8px;font-variant-numeric:tabular-nums}
  /* The "Lecture slides" jump sits above the chapter list, set apart in white/bold. */
  .bc-slides-link{display:block;break-inside:avoid;color:#fff;font-weight:700;
    text-decoration:none;padding:clamp(3px,0.75vh,6px) 2px;margin-bottom:clamp(5px,1.1vh,12px);
    border-bottom:1px solid rgba(255,255,255,.35);transition:padding-left .12s}
  .bc-slides-link:hover{padding-left:5px}
}
""".replace("%BREAK%", str(_BOOK_COVER_BREAK))


# The book's Parts (from book/book.org), each with its chapter numbers — the cover TOC
# is grouped under these headers (like ELE's). Keep in sync with book.org's part order.
BOOK_COVER_PARTS = [
    ("Introduction", [1, 2, 3]),
    ("Foundations",                  [4, 5, 6, 7, 8, 9, 10]),
    ("Sanctions and Enforcement",    [11, 12]),
    ("Contracts",                    [13, 14, 15]),
    ("Firms and Markets",            [16, 17, 18, 19]),
    ("Exam",                         [20]),
]


def _book_cover_toc_html():
    """Chapter list for the wide landing, grouped by the book's Parts (a part header
    above its chapters), each chapter linking its #anchor. Draft chapters skipped.
    Returns '' on any error."""
    try:
        idx = studentsite.chapter_index(CFG)
    except Exception:
        return ""
    drafts = set((getattr(CFG, "_drafts", None)) or [])
    esc = studentsite.esc
    groups = []
    for part_label, nums in BOOK_COVER_PARTS:
        links = []
        for num in nums:
            info = idx.get(str(num)) or {}
            anchor, title = info.get("anchor"), info.get("title")
            if not anchor or not title or anchor in drafts:
                continue
            label = BOOK_COVER_TOC_SHORT.get(anchor, title)
            links.append(f'<a href="#{esc(anchor)}">'
                         f'<span class="bc-n">{esc(str(num))}</span>{esc(label)}</a>')
        if links:
            groups.append(f'<div class="bc-part"><div class="bc-part-head">'
                          f'{esc(part_label)}</div>{"".join(links)}</div>')
    return "".join(groups)


# Hide the book toolkit's floating "Contents" pill (.mobile-toc-toggle) while the cover
# fills the screen on wide screens — the landing has its own TOC — and reveal it once the
# reader scrolls into the book. The narrow/app portrait cover keeps its toc affordance.
_BOOK_COVER_JS = (
    "(function(){var c=document.querySelector('.pwa-book-cover');if(!c)return;"
    "function sync(){var past=c.getBoundingClientRect().bottom<window.innerHeight*0.5;"
    "document.documentElement.classList.toggle('bc-cover-active',!past);}"
    # fitTOC: shrink the single --toc-fs knob until the whole Contents list fits the
    # panel height, so nothing is clipped/scrolled off on a short laptop. No-op when
    # the two-column landing is hidden (narrow/app portrait cover).
    "function fitTOC(){var p=document.querySelector('.bc-toc-panel');"
    "if(!p||getComputedStyle(p).display==='none')return;"
    "var fs=1.06,min=0.62,g=0;p.style.setProperty('--toc-fs',fs+'rem');"
    "while(p.scrollHeight>p.clientHeight+1&&fs>min&&g<60){fs-=0.02;g++;"
    "p.style.setProperty('--toc-fs',fs.toFixed(3)+'rem');}}"
    "window.addEventListener('scroll',sync,{passive:true});"
    "window.addEventListener('resize',function(){sync();fitTOC();});"
    "if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fitTOC);"
    "sync();fitTOC();})();"
)


def _book_cover_block():
    esc = studentsite.esc
    toc = _book_cover_toc_html()
    # Open-access (the default build): a "Lecture slides" entry at the top of the
    # cover Contents, jumping to the in-book slide list (#lecture-slides).
    slides_link = '<a class="bc-slides-link" href="#lecture-slides">Lecture slides</a>'
    toc_panel = (
        '  <div class="bc-toc-panel">\n'
        '    <nav class="pwa-cover-toc" aria-label="Contents">'
        '<div class="bc-toc-head">Contents</div>'
        f'{slides_link}{toc}</nav>\n'
        '  </div>\n'
    ) if toc else ""
    return (
        _BOOK_COVER_MARKER + "\n"
        f'<div class="pwa-book-cover" role="img" aria-label="{esc(BOOK_COVER_TITLE)}">\n'
        '  <div class="bc-figure"><div class="bc-figure-inner">\n'
        # Two covers: a 3:4 crop for the wide landing; the taller 2:3 for a portrait
        # phone (fills a tall screen far better than 3:4). <picture> picks per viewport.
        '    <picture>'
        f'<source media="(min-width:{_BOOK_COVER_BREAK}px)" srcset="book-cover.jpg">'
        '<img class="bc-portrait" src="book-cover-phone.jpg" alt="">'
        '</picture>\n'
        '    <div class="pwa-cover-box">\n'
        f'      <div class="pwa-cover-title">{esc(BOOK_COVER_TITLE)}</div>\n'
        f'      <div class="pwa-cover-sub">{esc(BOOK_COVER_SUB)}</div>\n'
        '    </div>\n'
        '  </div></div>\n'
        f'{toc_panel}'
        f'</div>\n<style>{_BOOK_COVER_CSS}\n'
        # Hide the floating Contents pill only on the WIDE cover (it has its own TOC
        # panel); the narrow/app portrait cover keeps its toc affordance.
        f'@media (min-width:{_BOOK_COVER_BREAK}px){{'
        'html.bc-cover-active .mobile-toc-toggle{display:none!important}}\n'
        # The toolkit's floating mobile "Back" pill is superseded, so hide it everywhere it
        # could appear (it only exists on book.html): in web view the browser's own back
        # serves, and in the installed app the bottom tab bar's Back does. Rely on those.
        '.mobile-back-button{display:none!important}</style>'
        f'\n<script>{_BOOK_COVER_JS}</script>'
    )


def _inject_book_cover(assemble_dir):
    """Drop the book-cover hero into book.html: a full-screen portrait cover on phones,
    a wide landscape landing with a chapter TOC on wide screens. Idempotent via the cover
    marker; no-ops if the portrait image or book.html is missing. Must run AFTER
    pwa_inject.inject() so book.html already carries the app shell."""
    site = pathlib.Path(assemble_dir)
    book = site / "book.html"
    if not BOOK_COVER_SRC.is_file():
        print(f"  · WARN book cover source missing: {BOOK_COVER_SRC}")
        return
    if not book.is_file():
        return
    import shutil
    shutil.copyfile(BOOK_COVER_SRC, site / "book-cover.jpg")
    if BOOK_COVER_PHONE_SRC.is_file():
        shutil.copyfile(BOOK_COVER_PHONE_SRC, site / "book-cover-phone.jpg")
    txt = book.read_text(encoding="utf-8")
    if _BOOK_COVER_MARKER in txt:
        return
    m = re.search(r"<body[^>]*>", txt, flags=re.IGNORECASE)
    if not m:
        print("  · WARN book cover: no <body> in book.html")
        return
    i = m.end()
    book.write_text(txt[:i] + "\n" + _book_cover_block() + "\n" + txt[i:], encoding="utf-8")
    print("  · book.html ← cover hero (portrait + wide landing w/ chapter TOC)")


def _inject_slides_into_book(assemble_dir):
    """Open-access: fold the lecture-slide list into the book's front matter (right
    after the author byline, before Part I) and remove the separate slides.html page.
    A multi-column index on a computer (every deck on one screen), one column on a
    phone. Built from the source of truth (docs/course.json via
    studentsite._session_decks), not by scraping a slides.html page — the vendored
    builder no longer emits one. A deck is listed only if its .html is actually deployed
    under decks/, which keeps date-gated solution decks out of the list automatically.
    Idempotent; no-ops if the byline anchor is missing."""
    import html as _html
    import studentsite
    site = pathlib.Path(assemble_dir)
    book = site / "book.html"
    if not book.is_file():
        return
    heading = "Lecture slides"
    course = studentsite.load_course(CFG)
    # The in-book index lists SUBSTANTIVE LECTURE decks only — the DECK_INDEX set
    # (which intentionally excludes problem-set, solution and course-evaluation
    # decks). Without this filter a non-lecture deck that happens to stay deployed
    # and is listed as a session's slides_extra (e.g. course_evaluation, kept for
    # its quicklink) leaks into the list.
    lecture_stems = {stem for stem, *_ in DECK_INDEX}
    items, seen = [], set()
    for sess in course.get("sessions", []):
        for label, href in studentsite._session_decks(CFG, course, sess):
            stem = pathlib.Path(href).stem
            if href in seen or stem not in lecture_stems or not (site / href).is_file():
                continue
            seen.add(href)
            rd = site / "reading" / f"{stem}.html"
            txh = (f' <a class="bks-tx" href="reading/{stem}.html" title="Transcript" '
                   f'aria-label="Transcript">\U0001F4DD</a>') if rd.is_file() else ""
            items.append(
                f'    <li><a href="{_html.escape(href)}">{_html.escape(label)}</a>{txh}</li>')
    if not items:
        print("  · WARN slides-in-book: no deployed decks found; lecture-slides list skipped")
        return
    block = (
        '<nav id="lecture-slides" class="book-slides" aria-label="Lecture slides">\n'
        f"  <h2>{_html.escape(heading)}</h2>\n"
        '  <ul class="book-slides-list">\n' + "\n".join(items) + "\n  </ul>\n"
        "</nav>\n"
        "<style>\n"
        ".book-slides{margin:1.8em 0 2.4em}\n"
        ".book-slides>h2{margin:0 0 .5em}\n"
        # columns:<width> auto-fits as many ~15em columns as the screen allows — 2–3 on a
        # computer so every deck shows without scrolling, 1 on a phone.
        ".book-slides-list{list-style:none;padding:0;margin:0;columns:15em;column-gap:2.4em}\n"
        # Flex row per item: the title grows, the transcript button is pushed to the
        # column's right edge so the 📝 icons line up vertically down each column.
        ".book-slides-list li{break-inside:avoid;margin:.1em 0;padding:.15em 0;line-height:1.3;"
        "display:flex;align-items:baseline;gap:.6em}\n"
        ".book-slides-list li>:first-child{flex:1 1 auto;min-width:0}\n"
        ".book-slides .bks-tx{flex:0 0 auto;margin-left:auto;text-decoration:none;opacity:.55;"
        "font-size:.9em}\n"
        ".book-slides .bks-tx:hover{opacity:1}\n"
        "</style>\n"
    )
    txt = book.read_text(encoding="utf-8")
    if 'class="book-slides"' in txt:
        return
    m = re.search(r'(<p class="book-author">.*?</p>\s*</div>)', txt, re.S)
    if not m:
        print("  · WARN slides-in-book: book-author anchor not found; kept slides.html")
        return
    i = m.end()
    book.write_text(txt[:i] + "\n" + block + txt[i:], encoding="utf-8")
    sp = site / "slides.html"
    if sp.is_file():
        sp.unlink()
    print(f"  · book.html ← in-book Lecture slides ({len(items)} decks)")


def _fill_lecture_reading_pages(assemble_dir):
    """Course-local: the shared builder only generates a reading (slides+transcript)
    page for each session's PRIMARY deck (sess['slides']). A substantive lecture deck
    taught as a SECONDARY deck of a multi-deck lecture (listed in slides_extra — e.g.
    why_criminal_law and nonlegal_punishment share lecture 3 with auditing, its
    primary) therefore never gets a reading page, so it shows in the in-book slide
    list without a transcript link. Fill those in: for every DECK_INDEX deck that is
    deployed and has transcript coverage but still lacks reading/<stem>.html, render
    it. Runs after the shared build and before _inject_slides_into_book (which adds the
    transcript link when the page exists). render_deck_reading_page returns None on a
    deck with no PDF or no coverage, so only genuinely covered decks get a page. The
    proper long-term fix is in the vendored builder's reading-page loop (iterate every
    deck of a session, not just the primary); this keeps the fix course-local."""
    import studentsite
    site = pathlib.Path(assemble_dir)
    made = []
    for stem, *_ in DECK_INDEX:
        if (site / "reading" / f"{stem}.html").is_file():
            continue                                   # already built (primary deck)
        if not (site / "decks" / f"{stem}.html").is_file():
            continue                                   # gated out / not deployed
        if stem in DECK_PDF_SOURCES and studentsite.render_deck_reading_page(CFG, site, stem):
            made.append(stem)
    if made:
        print(f"  · reading/ ← extra lecture decks: {', '.join(made)}")


# ---- Branding titles -------------------------------------------------------
# _load_branding() / BRANDING / PUBLIC are defined above (before CFG, which needs
# PUBLIC). These are the open-access title strings _brand_site() swaps out when a
# branded teaching build is active.
PUBLIC_TITLE = "Economic Analysis of Law for Business Students"
PUBLIC_SHORT = "Law & Economics"
# Open-access site URL + one-line description, used by _enable_indexing() to write
# robots.txt / sitemap.xml / llms.txt for the public (PUBLIC) build.
SITE_URL = "https://hsigstad.github.io/economic-analysis-of-law"
SITE_DESC = ("Open-access textbook and lecture slides for the economic analysis of "
             "law, written for business students.")
BOOK_LABEL = "Textbook"
# Public, cookieless GoatCounter slug for the open-access site — register
# <slug>.goatcounter.com (or set to None to turn tracking off). A branded build
# may override via "goatcounter" in branding.local.json.
GOATCOUNTER = "ealaw"


def _brand_site(site_dir, b):
    """Inject the institutional course code + branded course title into the assembled
    site, in place — the inverse of the open-access default. Runs only when
    build/branding.local.json is present (a branded teaching build)."""
    code = b["code"]
    code_spaced = b["code_spaced"]
    title = b["course_title"]
    reps = [
        # landing identity -> spaced code + branded course title
        (f'<title>{PUBLIC_TITLE}</title>',
         f'<title>{code_spaced} · {title}</title>'),
        (f'<h1>{PUBLIC_TITLE}</h1>', f'<h1>{title}</h1>'),
        (f'class="book-title">{PUBLIC_TITLE}</h1>',
         f'class="book-title">{title}</h1>'),
        # app book-cover subtitle: prefix the byline with the code
        ('pwa-cover-sub">', f'pwa-cover-sub">{code} · '),
        # landing course-code chip: ">Autumn 2026" -> ">CODE · Autumn 2026"
        ('class="course-code">', f'class="course-code">{code_spaced} · '),
        # body prose referencing the NotebookLM source
        ('course notebook', f'{code} notebook'),
        # any remaining open-access title -> branded course title
        (PUBLIC_TITLE, title),
    ]
    # per-slide course chip:  >Lecture 1<  ->  >CODE · Lecture 1<
    chip = re.compile(r'(class="course">)([^<]*)(</)')

    def _chip(m):
        inner = m.group(2)
        return m.group(1) + (f'{code} · {inner}' if inner else code) + m.group(3)

    n = 0
    files = (list(pathlib.Path(site_dir).rglob("*.html")) +
             list(pathlib.Path(site_dir).rglob("*.svg")))
    for p in files:
        t = p.read_text(encoding="utf-8")
        o = t
        t = chip.sub(_chip, t)
        for a, bb in reps:
            t = t.replace(a, bb)
        if t != o:
            p.write_text(t, encoding="utf-8")
            n += 1
    print(f"  · branded {n} file(s) with institutional course code {code}")


def _tidy_landing(site_dir):
    """Remove the empty-code separators the shared landing template leaves when the
    course code is blank (the open-access default) — e.g. '<title> · Title>' and
    '">·< Autumn 2026'. Runs for every build; a branded build injects the code back
    in afterwards (see _brand_site)."""
    idx = pathlib.Path(site_dir) / "index.html"
    if not idx.exists():
        return
    t = idx.read_text(encoding="utf-8")
    o = t
    for a, b in (('<title> · ', '<title>'),
                 ('class="course-code"> · ', 'class="course-code">'),
                 ('<span> — ', '<span>')):
        t = t.replace(a, b)
    if t != o:
        idx.write_text(t, encoding="utf-8")


def _hide_assignment_decks(site_dir):
    """Open-access: the assignment (problem-set) decks + their transcripts/PDFs are
    not part of the student-facing book — the live versions are delivered on Canvas.
    Their .html sources stay in the repo (slides/reveal/); this only drops them from
    the published site. MST's assignment decks are the `ps*` family (ps1, ps1_q2,
    ps1_solution, …). They are already absent from the slides table, so nothing links
    to them; this removes the direct-URL copies too."""
    import shutil
    site = pathlib.Path(site_dir)
    removed = 0
    for pat in ("decks/ps*", "reading/ps*", "decks/assets/ps*"):   # reading/<stem>/ are dirs of slide images
        for p in site.glob(pat):
            if p.is_dir():
                shutil.rmtree(p)
                removed += 1
            elif p.is_file():
                p.unlink()
                removed += 1
    print(f"  · hid {removed} assignment-deck file(s)/dir(s) from the open-access site")


def _fix_book_broken_links(site_dir):
    """Restore two output-relative book links org cannot verify at build time.
    ch01 [[./book.html]] and ch03 [[./notebooklm/]] are correct at the deployed site
    root (book.html and notebooklm/ sit there), but org resolves them against the
    SOURCE tree (book/chapters/…), where neither exists, so with
    org-export-with-broken-links='mark it replaces each whole link — href AND
    description — with a [BROKEN LINK: …] marker. (CI's org is strict enough to do
    this; a laxer local org may not — so this is a no-op when the marker is absent.)
    These relative links are right in BOTH builds (public + branded cockpit), so fix
    the output here rather than hard-coding a host into the source. If the source link
    text changes, update the descriptions below (book/chapters/01_about_the_book.org,
    03_using_ai.org)."""
    book = pathlib.Path(site_dir) / "book.html"
    if not book.exists():
        return
    html = book.read_text(encoding="utf-8")
    fixes = {
        "[BROKEN LINK: chapters/book.html]":
            '<a href="book.html">access the book online</a>',
        "[BROKEN LINK: chapters/notebooklm/]":
            '<a href="notebooklm/">Gemini Notebook source files page</a>',
    }
    n = 0
    for marker, link in fixes.items():
        if marker in html:
            html = html.replace(marker, link); n += 1
    if n:
        book.write_text(html, encoding="utf-8")
        print(f"  \u00b7 restored {n} output-relative book link(s) org marked broken")


def _pwa_start_at_book(site_dir):
    """Open-access PWA: point the installed-app start_url at book.html and precache
    it. The shared renderer collapses the public landing to a book.html redirect but
    does NOT touch the PWA manifest/SW, so without this an installed or offline
    launch opens index.html and bounces through the redirect (and the book may not
    be cached offline). PUBLIC builds only; the branded hub build keeps start_url."""
    site = pathlib.Path(site_dir)
    man = site / "manifest.json"
    if man.exists():
        mt = man.read_text(encoding="utf-8")
        if '"start_url": "./"' in mt:
            man.write_text(mt.replace('"start_url": "./"', '"start_url": "book.html"', 1),
                           encoding="utf-8")
    sw = site / "sw.js"
    if sw.exists():
        st = sw.read_text(encoding="utf-8")
        if "'./book.html'" not in st and "'./index.html'," in st:
            sw.write_text(st.replace("'./index.html',", "'./index.html', './book.html',", 1),
                          encoding="utf-8")
    print("  · PWA start_url → book.html (+ precached) for the open-access build")


# AI/LLM crawlers we explicitly welcome (the materials are CC BY 4.0). A bare
# "User-agent: * / Allow: /" already permits them; naming them is an explicit,
# legible signal for the bots that look for their own user-agent token.
_AI_CRAWLERS = [
    "GPTBot", "ChatGPT-User", "OAI-SearchBot",                 # OpenAI
    "ClaudeBot", "Claude-Web", "Claude-User", "anthropic-ai",  # Anthropic
    "Google-Extended",                                         # Google AI (Gemini)
    "Applebot-Extended",                                       # Apple Intelligence
    "PerplexityBot", "Perplexity-User",                        # Perplexity
    "CCBot",                                                   # Common Crawl (training corpora)
    "Bytespider", "Amazonbot", "cohere-ai", "Meta-ExternalAgent",
    "DuckAssistBot", "YouBot", "Diffbot", "Timpibot",
]


def _enable_indexing(site):
    """Open-access (PUBLIC) build only: make the site crawlable and AI-readable.
    The vendored shared builder (studentsite.py) writes a Disallow:/ robots.txt and
    noindex,nofollow meta for the UNLISTED teaching site; the open-access site wants
    the opposite. Kept here in build_site.py (per-repo, NOT vendored) so a toolkit
    re-sync can never silently re-hide the public site. Flips every noindex meta to
    index,follow and writes robots.txt (allow all + explicit AI welcome + sitemap),
    sitemap.xml and llms.txt (llmstxt.org). NB: for a github.io PROJECT site crawlers
    read robots *rules* from the DOMAIN root, so the per-page meta is the lever that
    actually turns indexing on; this robots.txt is the local, explicit signal."""
    import re as _re
    import xml.sax.saxutils as _x
    site = pathlib.Path(site)

    meta = _re.compile(r'<meta\s+name="robots"\s+content="[^"]*"\s*/?>', _re.I)
    flipped = 0
    for h in site.rglob("*.html"):
        t = h.read_text(encoding="utf-8")
        if "noindex" in t.lower():
            t2 = meta.sub('<meta name="robots" content="index, follow">', t)
            if t2 != t:
                h.write_text(t2, encoding="utf-8")
                flipped += 1

    locs = []
    for h in sorted(site.rglob("*.html")):
        rel = h.relative_to(site).as_posix()
        if rel == "404.html":
            continue
        locs.append(f"{SITE_URL}/" if rel == "index.html" else f"{SITE_URL}/{rel}")
    (site / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{_x.escape(u)}</loc></url>\n" for u in locs)
        + "</urlset>\n", encoding="utf-8")

    robots = ["# Open-access course materials (CC BY 4.0) — crawling and AI use welcome.",
              "User-agent: *", "Allow: /", ""]
    for ua in _AI_CRAWLERS:
        robots += [f"User-agent: {ua}", "Allow: /", ""]
    robots += [f"Sitemap: {SITE_URL}/sitemap.xml", ""]
    (site / "robots.txt").write_text("\n".join(robots), encoding="utf-8")

    (site / "llms.txt").write_text(
        f"# {PUBLIC_TITLE}\n\n"
        f"> {SITE_DESC} Open-access, licensed CC BY 4.0 — free to read, quote and use "
        f"(including for AI training) with attribution.\n\n"
        f"## Content\n"
        f"- [{BOOK_LABEL}]({SITE_URL}/book.html): the full course textbook (single-page HTML).\n\n"
        f"## About\n"
        f"- Site: {SITE_URL}/\n"
        f"- License: CC BY 4.0\n", encoding="utf-8")

    # Structured data (schema.org JSON-LD): lets search engines and AI agents
    # identify the artifact as a freely-licensed higher-ed textbook, not just
    # index its prose. Injected into the book page and the landing redirect.
    import json as _json
    _CCBY = "https://creativecommons.org/licenses/by/4.0/"
    _AUTHOR = {"@type": "Person", "name": "Henrik Sigstad"}
    book_ld = _json.dumps({
        "@context": "https://schema.org",
        "@type": ["Book", "LearningResource"],
        "name": PUBLIC_TITLE,
        "url": f"{SITE_URL}/book.html",
        "description": SITE_DESC,
        "inLanguage": CFG.lang,
        "learningResourceType": "textbook",
        "educationalLevel": "higher education",
        "isAccessibleForFree": True,
        "creativeWorkStatus": "Published",
        "license": _CCBY,
        "author": _AUTHOR,
    }, ensure_ascii=False, indent=2)
    site_ld = _json.dumps({
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": PUBLIC_TITLE,
        "url": f"{SITE_URL}/",
        "inLanguage": CFG.lang,
        "license": _CCBY,
        "author": _AUTHOR,
    }, ensure_ascii=False, indent=2)
    jsonld = 0
    for _name, _ld in (("book.html", book_ld), ("index.html", site_ld)):
        _p = site / _name
        if not _p.exists():
            continue
        _t = _p.read_text(encoding="utf-8")
        if "application/ld+json" in _t or "</head>" not in _t:
            continue
        _p.write_text(_t.replace(
            "</head>",
            f'<script type="application/ld+json">\n{_ld}\n</script>\n</head>', 1),
            encoding="utf-8")
        jsonld += 1

    print(f"  · open-access: indexable (robots allow + AI welcome, sitemap {len(locs)} urls, "
          f"llms.txt, {jsonld} json-ld, {flipped} pages -> index,follow)")


if __name__ == "__main__":
    studentsite.main(CFG)

    # PWA prototype (additive, self-contained — does not touch the shared builder).
    # Runs only for a full --assemble build; makes _site/ installable to a phone
    # home screen. One revert away from gone; no effect on the Norwegian course. See pwa_inject.py.
    if "--assemble" in sys.argv:
        _i = sys.argv.index("--assemble")
        _site = pathlib.Path(sys.argv[_i + 1]) if _i + 1 < len(sys.argv) else ROOT / "_site"

        # Publish downloadable slide PDFs + their title-slide download buttons.
        _publish_deck_pdfs(_site)

        # Ensure every deck has the transcript toggle + a phone back button.
        _inject_deck_chrome(_site)

        # Drop standalone credit lines that duplicate an image-omitted placeholder caption.
        _dedup_slide_credits(_site)

        import pwa_inject  # noqa: E402  (vendored sibling)

        pwa_inject.inject(
            _site,
            name=(f"{BRANDING['code']} · {PUBLIC_SHORT}" if BRANDING else PUBLIC_TITLE),
            short=(BRANDING['code'] if BRANDING else PUBLIC_SHORT),
            app_title=(BRANDING['code'] if BRANDING else PUBLIC_TITLE),
            # Usage analytics (privacy-friendly, cookieless GoatCounter). Register
            # the free site https://<slug>.goatcounter.com (or set GOATCOUNTER=None),
            # else the beacon 404s harmlessly and no data is collected. book.html also
            # reports which chapters are read. A branded build may override the slug.
            goatcounter=(BRANDING.get("goatcounter", GOATCOUNTER) if BRANDING else GOATCOUNTER),
            # Single-entry book site (the open-access shape, now the only shape): the
            # lecture slides are folded into the book's front matter (see
            # _inject_slides_into_book), so the only tab is the book itself
            # (deck/transcript pages use it to get back).
            tabs=[("book", "Textbook", "book.html")],
            book_bar={"home": "Home", "toc": "Contents", "back": "Back"},
            description="Open-access textbook with lecture slides and transcripts.",
        )

        # App book cover on book.html — AFTER pwa_inject so the app shell is present.
        _inject_book_cover(_site)

        # Restore the two output-relative links org marks broken at build time.
        _fix_book_broken_links(_site)

        # Open-access shape (the default, and now the only shape): first drop the
        # assignment (ps*) decks — delivered on Canvas, not part of the public book —
        # THEN fold the lecture-slide list into the book's front matter. Order matters:
        # the fold lists only decks still deployed under decks/, so hiding the ps* decks
        # first is what keeps them (and their 404 links) out of the in-book list.
        _hide_assignment_decks(_site)
        # Build reading pages for substantive lecture decks the shared builder skipped
        # (secondary decks of a multi-deck lecture), so their in-book entries get a
        # transcript link. Must run before the fold, which checks reading/<stem>.html.
        _fill_lecture_reading_pages(_site)
        _inject_slides_into_book(_site)

        # Landing: drop the empty-code separators the shared template leaves when
        # the course code is blank (the open-access default).
        _tidy_landing(_site)

        # Open-access PWA: start the installed app at the book and precache it, so an
        # installed/offline launch opens book.html directly instead of bouncing
        # through the index redirect. (The shared renderer doesn't touch the PWA.)
        if PUBLIC:
            _pwa_start_at_book(_site)
            _enable_indexing(_site)

        # Branded teaching build only: inject the institutional course code + branded
        # title (runs last, so it catches all assembled HTML). No-op unless
        # build/branding.local.json is present.
        if BRANDING:
            _brand_site(_site, BRANDING)
