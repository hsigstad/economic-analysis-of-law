# Lecture Slides

Live decks for this course are **reveal.js**, hand-authored as self-contained HTML.

## Structure

### `reveal/`
The live lecture decks. One self-contained HTML file per deck:

- `intro.html` — Course intro · What is Law & Economics · cost–benefit analysis
- `wirecard.html` — The Legal Incentives Model (B, p, S); crime as the first application
- `tort.html` — Tort law: strict liability
- `negligence.html` — Tort law: negligence
- `auditing.html` — Auditing and detection mechanisms
- `contracts.html` — Why do we need contracts? (Coase, gains from trade)
- `clauses.html` — Efficient/designing contracts (risk, damages, penalty clauses, M&A)
- `competition.html` — Competition I: cartels & leniency
- `competition2.html` — Competition II: dominance, vertical restraints, mergers
- `review.html` — Course review
- `ai_exam_prep.html` — Last lecture: using AI (NotebookLM) for exam prep — a link-hub to the graded-answer ladder `ai_niva.html` (A–F + real NotebookLM feedback pages) and the NotebookLM example solution `ai_losning_q1.html`
- `vote.html` — Phone poll page (student-facing)

Shared toolkit — fetched from the public **teach-kit** repo
(github.com/hsigstad/teach-kit) via `fetch-kit.sh` and **git-ignored** (no
committed copy; CI re-fetches at build time): `reveal/lib/` (reveal.js + Supabase
+ QR, so decks run offline), `reveal/theme.css` (course theme), `reveal/poll.js` +
`reveal/widget.js` (poll & plot widgets), `reveal/vote.html`, `reveal/config.js`.
Never hand-edit these — edit teach-kit and move its tag.

Course-owned (tracked here): `reveal/polls.js` (poll definitions),
`reveal/widgets.js` (widget definitions), the decks `reveal/*.html`, and
`reveal/assets/` (figures).

### `interactive/`
Prototype presenter + phone-poll pages (Supabase Realtime broadcast).

### `4review/`
Leftover review figures (`1review.pdf`, images).

## Live interaction

Polls use Supabase Realtime — see `docs/slides_plan.md` for the architecture and
`docs/poll_pedagogy.md` for authoring guidance.

## Authoring conventions

Follow the house **slide-deck creation playbook**
(`../../../teach/resources/slide-deck-creation-playbook.md`) — "power-slide" voice, **don't-telegraph**,
poll wording, and the **terminology rule**:

> **English term first, Norwegian legal term in parentheses on first use** — e.g. *mortgage (pant)*,
> *personal guarantee (personlig kausjon)*, *sole proprietorship (enkeltpersonforetak, ENK)*, *limited
> company (aksjeselskap, AS)*. Never a bare Norwegian term or bare abbreviation (AS / ENK / ANS) without its
> English gloss on first use. And in a vote poll list the options **once** — don't restate them in the stem.

Poll mechanics + "Predict → Reveal → Flip": `../../../teach/resources/interactive-slides.md`.

## Consistency

All decks align with the models, notation, and terminology defined in the
Foundations Toolkit (`book/foundations/`).

## History

Slides were previously **Beamer/Org** decks (an earlier era) under `1tort/`,
`2contracts/`, `3process/`. Those have been retired: the decks the redesigned
The kept topics were migrated to reveal.js, and the dropped topics (civil
procedure; the India / relational-contracts material, now taught in the Norwegian course)
were removed. See `docs/lecture_plan_2026.md` for the deck-by-deck disposition.
