# Economic Analysis of Law for Business Students

Open course materials for a graduate course in the economic analysis of law
(taught in English). This repository
holds the full course as editable source — a textbook, lecture decks, and problem
sets — released under
**[CC BY 4.0](LICENSE)** so other instructors can read, reuse, and adapt it.

**Live book & slides:** https://hsigstad.github.io/economic-analysis-of-law/
(built automatically from this repo by GitHub Actions.)

## Who this is for

Lecturers and teaching staff who want to **adopt or adapt** a graduate law-and-economics
course. Everything here is the real working source, not a cleaned-up export, so a fork
gives you exactly what the instructor uses. See **[ADAPTING.md](ADAPTING.md)** for how
to fork, build, and rebrand it as your own course.

> This is a public mirror of the teaching materials. Exams (upcoming and past),
> the exam question bank, and any student data are kept in a separate private
> repository.

## The idea

The course teaches students **how to think** about legal and business problems with
economic reasoning — incentives, uncertainty, enforcement, and decision-making —
rather than memorizing doctrine. It is built as a single coherent system: a small,
binding **Foundations Toolkit** (models, notation, assumptions) that every application
chapter, problem set, and exam must comply with.

## What's inside

- **`book/`** — the textbook in org-mode. `book/foundations/` defines the authoritative
  models; `book/chapters/` holds meta chapters and the applications (criminal law, torts,
  contracts, corporations, competition). Builds to HTML/PDF.
- **`slides/reveal/`** — hand-authored reveal.js lecture decks and problem-set solution
  decks, using a shared self-contained presentation toolkit.
- **`problem_sets/`** — assignments with model solutions.
- **`exams/`** — a mock exam with solution.
- **`syllabus/`** — course description and schedule.
- A buildable **student site + PWA** (`build/`, `docs/course.json`) that deploys to
  GitHub Pages, and **Claude Code authoring skills** (`.claude/skills/`) for drafting
  questions, solutions, and quality-checking chapters.

## Repository structure

```
economic-analysis-of-law/
├── book/               # Textbook (org-mode): foundations toolkit + chapters
├── slides/             # reveal.js lecture + solution decks (slides/reveal/)
├── problem_sets/       # Assignments with model solutions
├── exams/              # Mock exam (with solution)
├── syllabus/           # Course description and schedule
├── docs/               # course.json (single source of truth for dates) + authoring docs
├── ai/                 # QC rubrics, NotebookLM build, prompts
├── build/              # Site + book build scripts and PWA assets
└── .claude/skills/     # Authoring skills: qc, question, solution, slides
```

## Building

```bash
cd build && ./export_to_html.sh full          # rebuild the textbook HTML
python build/build_site.py --assemble _site   # assemble the full student site + PWA
```
Full build, adaptation, and rebranding instructions: **[ADAPTING.md](ADAPTING.md)**.
Authoring conventions (box types, org-mode syntax, the Foundations-Toolkit rules):
**[CONTRIBUTING.md](CONTRIBUTING.md)**.

## License & attribution

Licensed under **[CC BY 4.0](LICENSE)** — reuse and adapt freely with attribution.
Suggested credit: *"Adapted from Economic Analysis of Law for Business Students by
Henrik Sigstad (CC BY 4.0)."* Some third-party figures (photos, logos, excerpts) are
**not** covered by this license and remain their owners' — see [NOTICE](NOTICE).

## Contact

Henrik Sigstad.
