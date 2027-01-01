# CLAUDE.md

Graduate-level Law & Economics course repository. Content is written in **org-mode**, not markdown.

## Instructor-only material is kept out of this repo
Exams, drafts, the question bank (`source_questions/`), instructor docs, feedback data, and
any student data live in a separate private repository, not here. Enforced by
`build/private_paths.txt` + `build/check_public_safe.py` (CI + optional pre-commit, and a
**pre-push hook** that blocks the push itself — activate per clone with
`git config core.hooksPath build/git-hooks`) — run it before committing anything sensitive;
a file calling itself "repo-only" is not protection, list it in `private_paths.txt`. The same
guard also refuses any tracked image not catalogued in a provenance manifest
(`slides/reveal/assets/{third-party,ai,own}-images.json`) and any SVG that embeds a real raster.

Likewise, **copyrighted third-party slide images** (news screenshots, press photos, logos,
filings, infographics, book covers) are **not** shipped here: public decks carry captioned
placeholders (`<figure class="img-omitted">` + an injected `<style id="img-omitted-style">`),
and the real pixels live in **`MST0035-private/slides-assets/`**. Strip-list = non-free entries
of `slides/reveal/assets/third-party-images.json`; freely-licensed/AI (`ai-images.json`)/own
graphics stay as real pixels. Tool: `build/img_strip.py`. **To build teaching decks with real
images:** `python build/img_strip.py . restore` (lossless). Never commit a restored tree (pixels
are gitignored via `slides/reveal/assets/.gitignore`). Full workflow: `docs/image_strip_workflow.md`.

## Role

Claude acts as **consistency checker and refactoring assistant**, not autonomous author.
Do not introduce new theories, expand scope, add doctrinal detail, or improve prose stylistically.
The instructor retains judgment. See `workflow/claude_code_usage.md`.

## Critical constraint

The **Foundations Toolkit** (`book/foundations/`) is the binding specification.
All application chapters, problem sets, and exams must comply with it.
No silent theory imports — do not introduce concepts, notation, or assumptions not defined in the toolkit.

## Key files

| File | Purpose |
|------|---------|
| `CONTRIBUTING.md` | Contribution rules, box types, org-mode syntax, linking conventions |
| `README.md` | Repository structure and pedagogical philosophy |
| `workflow/claude_code_usage.md` | Claude Code interaction model |
| `workflow/course_boundaries.org` | What the course does NOT cover |
| `workflow/interaction_principles.org` | Box semantics and pedagogical constraints |
| `workflow/chapter_structure.org` | Mandatory chapter structure and templates |
| `workflow/example_solution_template.org` | Solution writing templates and reasoning grammar |
| `workflow/feedback_question_writing.md` | Instructor preferences for writing questions and solutions |
| `book/foundations/foundations_toolkit.org` | Consolidated framework summaries |
| `book/foundations/notation.org` | Canonical notation (B, p, S) |
| `book/foundations/glossary.org` | Term definitions |
| `book/foundations/assumptions.org` | Core assumptions |

## Repository structure

- `book/foundations/` — Authoritative models and primitives (chapters 04-10)
- `book/chapters/` — Meta chapters (01-03) and application chapters (11+)
- `problem_sets/` — Exercises and solutions (`ideas.org` for question ideas)
- `exams/` — Exams, rubrics, past exams
- `syllabus/` — Course description and schedule
- `slides/` — reveal.js lecture decks. **Authoring conventions: the slide-deck playbook** (`../../teach/resources/slide-deck-creation-playbook.md`) — power-slide voice, don't-telegraph, and the **English-term-first (Norwegian legal term in parentheses)** rule. See also `slides/README.md`.
- `workflow/` — Checklists, prompts, templates, reference docs
- `build/` — Export scripts (HTML, PDF)
- `ai/prompts/` — System prompts (solution generator, feedback, checkers)
- `ai/scripts/` — Feedback pipeline scripts
- `ai/dist/` — Generated prompts (output of build_prompts.py)

## Build

```bash
cd build/ && ./export_to_html.sh   # HTML export
cd build/ && ./export_to_pdf.sh    # PDF via LaTeX
```

## Deploying (two separate sites)

A push to `main` auto-publishes. There are **two** independent sites, and this is the #1 source of cross-session confusion:

1. **Student site** — `https://hsigstad.github.io/economic-analysis-of-law/`, built by `.github/workflows/pages.yml` on pushes touching `docs/ slides/reveal/ exams/past_exams/ syllabus/ book/ build/ ai/notebooklm/` (+ weekly cron, `workflow_dispatch`). It **gates drafts**: chapter CUSTOM_IDs in `docs/course.json` → `book.draft_chapters` render as "coming soon" placeholders. To publish a chapter, remove its id there. Not encrypted.
2. **Instructor cockpit** — `https://hsigstad.github.io/teach/` (encrypted), built from the **teach** repo, bundling this book **UNGATED** (drafts visible). **A push here does NOT rebuild the cockpit on its own** — `pages.yml` fires a `repository_dispatch` to teach, but only if repo secret `TEACH_DISPATCH_TOKEN` (PAT, contents:write on hsigstad/teach) is set. Unset → the cockpit refreshes on a teach push / its daily cron / a manual run.

- **Policy:** push→Action — the site is built and deployed only by `pages.yml` (native GitHub Actions, no gh-pages branch); there is no local deploy script.
- **Checking a chapter after edits:** students see the *gated* student site; drafts you're working on are visible only in the *cockpit's* ungated book (Book workbench → "Chapters in progress"). Looking at the wrong one makes content seem missing.
- Cockpit mechanics: see the teach repo's `CLAUDE.md` "Deploying" section.

## Skills

Course content is generated and QC'd by Claude-native skills. Reach for them:

- **`/solution`** — draft/refine a good-answer box + example solution for any question
  (exam, problem set, book), then lint + QC. (Replaces the old `/exam`.)
- **`/question`** — draft/refine an exam-style question, then lint + QC.
- **`/feedback`** — per-student feedback batch + class feedback deck.
- **`/qc`** — chapter quality control.

Rules all three read: `workflow/feedback_question_writing.md` (binding), the template,
`canonical_framework_labels.org`, the foundations toolkit. Mechanical lint:
`build/lint_book.py`. LLM rubrics: `ai/qc/rubrics/*.md`. Record load-bearing feedback in
`ai/feedback/edit_log.jsonl`. (Skills live in `~/teach/.claude/skills/`, globally
symlinked into `~/.claude/skills/` so they load from any start folder.)

### Live Canvas is a THIRD, separate target
Editing `docs/course.json` and pushing updates the student site, but **does NOT touch the live Canvas pages** (`<canvas-host>/courses/<id>`). The committed `docs/canvas/*.html` are just regenerated source — pushing the live Canvas page bodies is a separate step via the **`/canvas` skill** (`PUT /api/v1/courses/2876/pages/<slug>`). Slugs: exam→`information-about-the-exam`, coursework→`workrequirement-in-the-course`, schedule→`schedule-and-deadlines`. When overwriting a page body, preserve the Canvas **DesignPLUS** wrapper the live body carries (a leading `index.app.css` `<link>` + trailing `dp_app.js` `<script>`) — a raw overwrite strips it. This gap is a recurring source of Canvas drift: `course.json` session titles/deadlines get updated and the site redeploys, but Canvas silently keeps the old schedule until someone re-pushes.
