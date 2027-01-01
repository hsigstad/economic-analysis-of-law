# Quality Control

Quality control is Claude-native — run the **`/qc` skill**.

## Usage

Invoke `/qc` and name the chapter(s) ("QC chapter 15", "check chapters 12,13"). The skill
runs `build/lint_book.py` then checks each chapter against the rubrics in `ai/qc/rubrics/`
(one Claude agent per rubric), aggregating findings by severity.

## Documentation

See `ai/qc/README.md` for full documentation including:
- Architecture overview
- Available aspects
- Adding new aspects
- Output format
