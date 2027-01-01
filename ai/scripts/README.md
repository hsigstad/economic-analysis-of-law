# AI Scripts

Deterministic helper scripts. **All LLM work is Claude-native** — it runs through the Claude Code skills, not scripts here:

- **`/qc`** — chapter quality control (runs `build/lint_book.py` + the `ai/qc/rubrics/` agents)
- **`/solution`** — draft a good-answer box + example solution for a question
- **`/question`** — draft/refine an exam-style question
- **`/feedback`** — per-student feedback batch + the class feedback deck

The deterministic scripts below do extraction / HTML / text mechanics only (no LLM calls).

## Scripts

| Script | What it does |
|---|---|
| `prepare_feedback_csv.py` | Extract answers from PDF/DOCX submissions into a flat CSV (one row per student × question). Step 1 of feedback — the `/feedback` skill then writes the feedback in-context. |
| `render_feedback_html.py` | Render per-student feedback to HTML. |
| `sentence_split.py` | Sentence-splitting helper. |
| `build_prompts.py` | Assemble the prompt docs in `ai/dist/` from their parts. |

## Feedback flow (Claude-native)

```bash
# 1. extract submissions to a CSV (deterministic)
python ai/scripts/prepare_feedback_csv.py \
    --submissions-dir path/to/submissions/ --config config.json \
    --output feedback_input.csv
# 2. run the /feedback skill — Claude writes per-student feedback + the class deck
# 3. render_feedback_html.py turns the feedback into HTML
```

Student submission CSVs (`feedback_*.csv`) are gitignored — never commit student data.
