# Edit-feedback log

`edit_log.jsonl` is an append-only record of **raw feedback on generated/authored
solutions and questions** — paired with the text as it was, the verbatim comment,
and what changed. It is the long-term training corpus behind
`workflow/feedback_question_writing.md` and the solution-generator prompt
(`ai/prompts/solution_generator.md`): the curated doc is a lossy summary, this is
the source data it is distilled from.

Git already stores every before/after diff. What it does **not** store is the
*verbatim rationale* for a change — the one-line reason that is the highest-signal
training data. That is what this log preserves.

## Schema (one JSON object per line)

| field | meaning |
|-------|---------|
| `date` | ISO date of the feedback (`YYYY-MM-DD`). |
| `source` | who/where: `henrik-session` (direct in-session feedback) or `annotation:<annotator>` (a hypothes.is annotation, via the `fetch-annotations` skill). |
| `artifact` | what was edited, e.g. `PS3 Q1 solution`, `exam2026 Q2`, `ch.14`. |
| `locator` | where inside it, e.g. `good-answer box`, `Incentives section`, `conditional conclusion`. |
| `before` | the text as it was (verbatim excerpt; may be trimmed with `…`). |
| `comment` | the feedback **verbatim** — the user's / annotator's own words. The load-bearing field; do not paraphrase. |
| `after` | the text as changed (verbatim excerpt), or a short description + `commit` ref. |
| `principle` | one-line distilled rule the change implies. |
| `folded_into` | where the principle already lives (`feedback_question_writing.md#<section>`, `solution_generator.md`, …) or `"not yet"`. |
| `commit` | (optional) public-repo commit sha of the change, for exact before/after. |

Fields `before`/`after`/`commit` may be omitted when reconstructable from git;
`comment` and `principle` should always be present.

## How it is maintained

- **In editing sessions:** append an entry for each piece of load-bearing
  feedback as it is given (routine mechanical trims need not be logged). This is a
  standing step of solution/question-editing sessions.
- **From web annotations:** the `fetch-annotations` skill should, in its step-7
  "write the response log" stage, **also** append one entry here per
  applied/reworded annotation (`source: annotation:<annotator>`), in addition to
  its human-readable `.claude/annotation_responses_{date}.md`. See "Integration"
  below.

## Re-distillation (the payoff)

Periodically (or when the log has grown), run a pass that reads the whole log plus
the current `feedback_question_writing.md` and `solution_generator.md`, and:
1. proposes guidance/prompt updates grounded in *all* accumulated raw feedback,
2. flags contradictions or drift between entries and the current guidance,
3. surfaces recurring before→after→comment triples as few-shot examples.
Set each absorbed entry's `folded_into` so it is clear what is already captured.
Filter by `source` when the aim is Henrik-specific style (annotations may come
from TAs/coauthors).

## Integration with `fetch-annotations`

The `fetch-annotations` skill and this log are complementary, not merged:
- `fetch-annotations` keeps its per-run human-readable markdown log
  (`$COURSE/.claude/annotation_responses_{date}.md`) — good for review.
- It should *additionally* append structured rows here so annotation-driven edits
  join the same corpus the prompt is re-distilled from. The `source` field keeps
  them distinguishable from Henrik's direct feedback.

This keeps one queryable training corpus (`edit_log.jsonl`) fed by both channels —
in-session instructor feedback and web annotations — without changing how either
is reviewed day to day.

**Exact change to make in the `fetch-annotations` skill (research-kit).** In step 7,
after writing `.claude/annotation_responses_{date}.md`, append one row here per
annotation that was *applied or reworded* (skip pure "skip"s):

```json
{"date":"<YYYY-MM-DD>","source":"annotation:<annotator>","artifact":"<file/area>",
 "locator":"<section or quote>","before":"<quoted text>","comment":"<the annotation, verbatim>",
 "after":"<what was applied>","principle":"","folded_into":"pending re-distillation"}
```

Leave `principle`/`folded_into` for the periodic re-distillation pass. Status: not yet
wired into the shared skill (edit must be applied where research-kit is writable).
