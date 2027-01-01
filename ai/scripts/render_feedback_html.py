"""
Render per-student feedback JSON as a self-contained HTML page.

Input is the per-student assembled dict with one or more questions.

Usage:
    python3 render_feedback_html.py feedback.json -o feedback.html

Or as a library:
    from render_feedback_html import render_html
    render_html(student_data, "output.html")
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
from typing import Dict, Any, List, Optional

# ---------------------------------------------------------------------------
# Color mapping
# ---------------------------------------------------------------------------

RATING_COLORS = {
    "Strong": "#2e7d32",
    "Medium": "#f57f17",
    "Weak": "#c62828",
}

RATING_BG = {
    "Strong": "#e8f5e9",
    "Medium": "#fff8e1",
    "Weak": "#ffebee",
}

CRITERION_LABELS = {
    "responsiveness": "Responding to the question",
    "frameworks": "Choice of theory",
    "reasoning": "Economic reasoning",
    "case_connection": "Connection to case",
    "assumptions": "Assumptions",
}

# ---------------------------------------------------------------------------
# HTML template (per-student document)
# ---------------------------------------------------------------------------

_CSS = """\
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  line-height: 1.6; color: #222; max-width: 900px; margin: 0 auto; padding: 20px;
}
h1 { font-size: 1.3rem; margin-bottom: 4px; }
.meta { color: #666; font-size: 0.85rem; margin-bottom: 24px; }
.question-section { margin-bottom: 36px; border-bottom: 2px solid #e0e0e0; padding-bottom: 24px; }
.question-section:last-child { border-bottom: none; }
h2 { font-size: 1.15rem; margin: 0 0 12px; }

/* Criteria table */
.criteria-table { border-collapse: collapse; width: 100%; margin-bottom: 16px; }
.criteria-table th, .criteria-table td { padding: 8px 12px; text-align: left;
                                          border: 1px solid #ddd; font-size: 0.9rem; }
.criteria-table th { background: #fafafa; font-weight: 600; }
.criteria-table .rating-cell { font-weight: 600; text-align: center; width: 80px; }
.criteria-table .summary-cell { color: #444; }
.criteria-table .action-cell { width: 100px; text-align: center; }
.see-examples-btn { background: none; border: none; color: #1565c0; cursor: pointer;
                    font-size: 0.85rem; padding: 4px 8px; }
.see-examples-btn:hover { text-decoration: underline; }

/* Examples row (hidden by default, shown via JS) */
.examples-row { display: none; }
.examples-row.open { display: table-row; }
.examples-row td { background: #fafafa; padding: 12px 16px; border: 1px solid #ddd; border-top: none; }
.examples-section { margin-bottom: 10px; }
.examples-section:last-child { margin-bottom: 0; }
.examples-section h4 { font-size: 0.85rem; color: #555; margin-bottom: 6px; font-weight: 600; }
.example-item { margin: 6px 0; }
.example-item .quote { background: #fffde7; border-left: 3px solid #f9a825;
                       padding: 6px 10px; margin: 2px 0; font-style: italic;
                       font-size: 0.85rem; }
.example-item .explanation { color: #555; font-size: 0.85rem; margin-top: 4px;
                             display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.example-item .explanation-text { flex: 1; }
.dx-tag { display: inline-block; background: #e3f2fd; color: #1565c0; font-size: 0.72rem;
          padding: 2px 8px; border-radius: 3px; font-weight: 500; white-space: nowrap; flex-shrink: 0; }

/* Question assessment (for responsiveness criterion) */
.question-assessment { margin: 10px 0; padding-bottom: 10px; border-bottom: 1px solid #eee; }
.question-assessment:last-child { border-bottom: none; }
.question-text { color: #333; font-size: 0.9rem; margin-bottom: 4px; }
.assessment-text { color: #555; font-size: 0.85rem; }

/* Feed-forward */
.feed-forward { margin: 0 0 16px 0; }
.feed-forward ul { margin-left: 18px; }
.feed-forward li { margin-bottom: 4px; font-size: 0.93rem; }
h3 { font-size: 1rem; margin: 14px 0 6px; color: #333; }

/* Question + answer (collapsed) */
details.question-answer { margin-bottom: 16px; }
details.question-answer summary { cursor: pointer; color: #1565c0; font-size: 0.9rem;
                                   margin-bottom: 6px; }
.qa-label { font-weight: 600; font-size: 0.85rem; color: #555; margin: 10px 0 4px; }
.qa-label:first-of-type { margin-top: 6px; }
.qa-body { background: #fafafa; border: 1px solid #e0e0e0; padding: 12px 14px;
           font-size: 0.88rem; white-space: pre-wrap; line-height: 1.5; }

/* Lecturer note */
.lecturer-note { background: #f3e5f5; border-left: 4px solid #7b1fa2;
                 padding: 12px 16px; margin: 12px 0; font-size: 0.9rem; }
.lecturer-note strong { color: #7b1fa2; }

@media (max-width: 600px) {
  body { padding: 12px; }
  .criteria-table th, .criteria-table td { padding: 4px 8px; font-size: 0.85rem; }
}
"""

_JS = """\
function toggleExamples(btn, rowId) {
  const row = document.getElementById(rowId);
  if (row.classList.contains('open')) {
    row.classList.remove('open');
    btn.textContent = 'See examples';
  } else {
    row.classList.add('open');
    btn.textContent = 'Hide';
  }
}
"""

# ---------------------------------------------------------------------------
# Rendering helpers
# ---------------------------------------------------------------------------


def _esc(text: str) -> str:
    return html.escape(text)


def _has_examples(criterion: Dict[str, Any]) -> bool:
    """Check if a criterion has any examples."""
    examples = criterion.get("examples", {})
    worked = examples.get("what_worked", [])
    improve = examples.get("could_improve", [])
    return bool(worked or improve)


def _render_examples_content(criterion: Dict[str, Any]) -> str:
    """Render the examples content (without wrapper) for a criterion."""
    examples = criterion.get("examples", {})
    worked = examples.get("what_worked", [])
    improve = examples.get("could_improve", [])
    name = criterion.get("name", "")

    if not worked and not improve:
        return ""

    parts = []

    # Special rendering for responsiveness: question in bold, assessment below
    if name == "responsiveness":
        if improve:
            parts.append('<div class="examples-section">')
            for ex in improve:
                question = ex.get("quote", "")
                assessment = ex.get("explanation", "")
                parts.append(
                    f'<div class="question-assessment">'
                    f'<div class="question-text"><strong>{_esc(question)}</strong></div>'
                    f'<div class="assessment-text">{_esc(assessment)}</div>'
                    f'</div>'
                )
            parts.append('</div>')
        return "\n".join(parts)

    # Standard rendering for other criteria
    if worked:
        parts.append('<div class="examples-section">')
        parts.append('<h4>What worked</h4>')
        for ex in worked:
            quote = ex.get("quote", "")
            explanation = ex.get("explanation", "")
            parts.append(
                f'<div class="example-item">'
                f'<div class="quote">&ldquo;{_esc(quote)}&rdquo;</div>'
                f'<div class="explanation"><span class="explanation-text">{_esc(explanation)}</span></div>'
                f'</div>'
            )
        parts.append('</div>')

    if improve:
        parts.append('<div class="examples-section">')
        parts.append('<h4>What could improve</h4>')
        for ex in improve:
            quote = ex.get("quote", "")
            explanation = ex.get("explanation", "")
            tag = ex.get("tag", "")
            tag_html = f'<span class="dx-tag">{_esc(tag)}</span>' if tag else ""
            parts.append(
                f'<div class="example-item">'
                f'<div class="quote">&ldquo;{_esc(quote)}&rdquo;</div>'
                f'<div class="explanation"><span class="explanation-text">{_esc(explanation)}</span>{tag_html}</div>'
                f'</div>'
            )
        parts.append('</div>')

    return "\n".join(parts)


def _render_criteria_table(criteria: List[Dict[str, Any]], question_idx: int) -> str:
    """Render the criteria table with expandable examples as inline rows."""
    rows = []

    for i, crit in enumerate(criteria):
        name = crit.get("name", "")
        rating = crit.get("rating", "")
        summary = crit.get("summary", "")

        label = CRITERION_LABELS.get(name, name)
        color = RATING_COLORS.get(rating, "#757575")
        bg = RATING_BG.get(rating, "#fff")

        row_id = f"examples-q{question_idx}-c{i}"
        has_ex = _has_examples(crit)

        if has_ex:
            # Use different button text for responsiveness criterion
            btn_text = "See explanation" if name == "responsiveness" else "See examples"
            action_html = (
                f'<button class="see-examples-btn" onclick="toggleExamples(this, \'{row_id}\')">'
                f'{btn_text}</button>'
            )
        else:
            action_html = ""

        # Main criterion row
        rows.append(
            f'  <tr>\n'
            f'    <th>{_esc(label)}</th>\n'
            f'    <td class="rating-cell" style="color:{color};background:{bg}">{_esc(rating)}</td>\n'
            f'    <td class="summary-cell">{_esc(summary)}</td>\n'
            f'    <td class="action-cell">{action_html}</td>\n'
            f'  </tr>'
        )

        # Examples row (hidden by default, spans all columns)
        if has_ex:
            examples_content = _render_examples_content(crit)
            rows.append(
                f'  <tr class="examples-row" id="{row_id}">\n'
                f'    <td colspan="4">{examples_content}</td>\n'
                f'  </tr>'
            )

    table = (
        '<table class="criteria-table">\n'
        '  <tr><th>Criterion</th><th>Rating</th><th>Summary</th><th></th></tr>\n'
        + "\n".join(rows)
        + "\n</table>"
    )

    return table


def _render_feed_forward(items: List[str]) -> str:
    if not items:
        return ""
    lines = [
        '<div class="feed-forward">',
        "<h3>Feed-forward</h3>",
        '<ul>',
    ]
    for item in items:
        lines.append(f"  <li>{_esc(item)}</li>")
    lines.append("</ul>")
    lines.append("</div>")
    return "\n".join(lines)


def _render_question_and_answer(question_text: str, answer_text: str) -> str:
    parts = ['<details class="question-answer">', "  <summary>Show the question and your answer</summary>"]
    if question_text:
        parts.append(f'  <div class="qa-label">Question</div>')
        parts.append(f'  <div class="qa-body">{_esc(question_text)}</div>')
    if answer_text:
        parts.append(f'  <div class="qa-label">Your answer</div>')
        parts.append(f'  <div class="qa-body">{_esc(answer_text)}</div>')
    parts.append("</details>")
    return "\n".join(parts)


def _render_lecturer_note(note: Optional[str]) -> str:
    if not note:
        return ""
    return (
        '<div class="lecturer-note">'
        f"<strong>Lecturer note:</strong> {_esc(note)}"
        "</div>"
    )


def _render_question(q: Dict[str, Any], question_idx: int) -> str:
    """Render a single question section."""
    label = q.get("question_label", "")
    question_text = q.get("question_text", "")
    answer_text = q.get("answer_text", "")
    fb = q.get("feedback", {})

    criteria = fb.get("criteria", [])
    feed_forward = fb.get("feed_forward", [])
    lecturer_note = fb.get("lecturer_note")

    # Strip "q" prefix from label for display (e.g., "q1" -> "1", "q2a" -> "2a")
    display_label = label[1:] if label.startswith("q") else label
    heading = f"Question {_esc(display_label)}" if label else "Question"

    parts = [
        '<div class="question-section">',
        f"<h2>{heading}</h2>",
    ]

    parts.append(_render_question_and_answer(question_text, answer_text))
    parts.append(_render_criteria_table(criteria, question_idx))
    parts.append(_render_feed_forward(feed_forward))
    parts.append(_render_lecturer_note(lecturer_note))
    parts.append("</div>")

    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def render_html(student_data: Dict[str, Any], output_path: str) -> None:
    """Generate standalone HTML from per-student assembled JSON and write to file."""
    student_id = student_data.get("student_id", "")
    timestamp = student_data.get("timestamp", "")
    questions = student_data.get("questions", [])

    title = f"Feedback — {_esc(student_id)}" if student_id else "Feedback"

    meta_parts = []
    if student_id:
        meta_parts.append(f"Student: {student_id}")
    if timestamp:
        meta_parts.append(timestamp)
    meta_line = _esc(" | ".join(meta_parts)) if meta_parts else ""

    question_sections = "\n\n".join(_render_question(q, i) for i, q in enumerate(questions))

    doc = f"""\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
{_CSS}
</style>
<script>
{_JS}
</script>
</head>
<body>
<h1>Feedback</h1>
<div class="meta">{meta_line}</div>

{question_sections}

</body>
</html>
"""

    pathlib.Path(output_path).write_text(doc, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render per-student feedback JSON as standalone HTML."
    )
    parser.add_argument("input_json", help="Path to per-student feedback JSON file")
    parser.add_argument("-o", "--output", default="feedback.html", help="Output HTML path")
    args = parser.parse_args()

    data = json.loads(pathlib.Path(args.input_json).read_text(encoding="utf-8"))
    render_html(data, args.output)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
