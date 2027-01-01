# Course site (`docs/`)

Student-facing website for **Economic Analysis of Law for Business Students**,
served by **GitHub Pages** via the native **GitHub Actions** deploy path.

Public URL once Pages is enabled: **https://hsigstad.github.io/economic-analysis-of-law/**

## What the public site is

The deployed public site is a **book + slides** site: the textbook, the lecture
decks (folded into the book, each with its transcript and reading page), and the
Gemini Notebook source files. Course administration — the schedule, exam logistics,
problem-set hand-in, and announcements — lives on **Canvas**, not here.

This shape is selected automatically by the **absence** of
`build/branding.local.json` (`PUBLIC = BRANDING is None` in `build/build_site.py`).
CI has no such file, so it publishes the neutral, code-free book+slides site. The
same builder with `branding.local.json` **present** (Henrik's local branded build)
injects the institutional code/title **and** produces the full teaching hub
(roadmap, exam, syllabus and problem-set pages) — that build is intentionally kept.

## How it deploys (no gh-pages branch)

Every push to `main` that touches the build inputs runs
`.github/workflows/pages.yml`:

1. builds the textbook from its org source with Emacs (`build/export_to_html.sh full`),
2. fetches the shared slide toolkit (`slides/fetch-kit.sh` → `slides/reveal/`),
3. assembles the site (`build/build_site.py --assemble _site`),
4. builds the Gemini Notebook source files, and
5. deploys `_site` **straight to Pages** via `actions/upload-pages-artifact` +
   `actions/deploy-pages`.

There is **no `gh-pages` branch** and nothing generated is committed on `main`:
the whole `_site` is rebuilt from the canonical sources each run, so the live
site can never drift from source. The decks live **only** in `slides/reveal/`;
CI copies them into `_site/decks/` at build time.

| Source (committed, canonical) | Becomes on the live site |
|---|---|
| `book/book-html.org` (via Emacs) | `book.html` (+ `book-style.css`) |
| `slides/reveal/` | `decks/` (reveal.js lecture decks), folded into the book |
| `docs/course.example.json` → `docs/course.json` (CI) | draft-chapter gating |
| `ai/notebooklm/` | `notebooklm/` source files |
| `docs/.nojekyll` | `.nojekyll` |

Generated files (`docs/index.html`, `_site/`) are **git-ignored** — never commit them.

### One-time: enable Pages
GitHub → repo **Settings → Pages** → *Build and deployment* → **Source = GitHub
Actions**. (The `configure-pages` step in the workflow sets this automatically
when the token allows; there is no branch to pick.) The site is kept
**unlisted**: pages carry `noindex, nofollow` and `robots.txt` disallows crawlers.

## `course.json` is not tracked here

The real delivery config (`docs/course.json`) holds the live schedule, exam
datetime, room/section and Canvas ids — delivery/institution-specific, so it is
**git-ignored** and stays out of this public repo (see `build/private_paths.txt`).

- **CI** materializes `docs/course.json` from the committed, sanitized
  **`docs/course.example.json`** before building. The public book + slides site
  needs essentially only `book.draft_chapters` from it (the deck list is the
  `DECK_INDEX` constant in `build/build_site.py`, not read from `course.json`).
- **Locally**, keep your real `docs/course.json` (copy it from the example and
  fill in your delivery's dates, room, and Canvas ids). The full teaching build
  and the Canvas page generator (`build/build_canvas.py`) read it.

To change which chapters are published, edit `book.draft_chapters` in your local
`course.json` (and keep the example in step if the structure changes): chapter
CUSTOM_IDs listed there render as "coming soon" placeholders; remove an id to
publish that chapter. Drafts stay in the org source either way.

## Build / preview locally

```bash
build/export_to_html.sh full        # (re)build book/book-html.html from org
python build/build_site.py --assemble _site   # assemble the site into ./_site
python3 -m http.server -d _site 8000          # serve it
```

With no `build/branding.local.json`, the assemble produces the public book+slides
shape (what CI publishes); with one present it produces the full, branded teaching
hub. **Policy: publish by pushing to `main`** and letting the Action deploy — do
not hand-deploy.

## Two separate sites (a recurring source of confusion)

1. **Student site** — this repo, `https://hsigstad.github.io/economic-analysis-of-law/`,
   gates drafts (`book.draft_chapters`). Not encrypted.
2. **Instructor cockpit** — `https://hsigstad.github.io/teach/` (encrypted), built
   from the **teach** repo, bundling this book **UNGATED** (drafts visible). A push
   here fires a `repository_dispatch` to teach only if the repo secret
   `TEACH_DISPATCH_TOKEN` is set; otherwise the cockpit refreshes on its own
   push / daily cron / manual run. See the teach repo's `CLAUDE.md`.

When checking a chapter after edits: students see the *gated* student site;
drafts in progress are visible only in the *cockpit's* ungated book. Looking at
the wrong one makes content seem missing.

## Division of labour with Canvas

The public site holds the **learning content** (book + slides). Canvas carries
**administration** — schedule, exam info, problem-set hand-in and approval, and
announcements — plus one link back to this site. Nothing is duplicated.

> **Do not publish here:** live/upcoming exam papers, graded solutions, or any
> material that must stay behind login. Those belong in Canvas / the private repo.
