==================================================
OUTPUT FORMAT: STRUCTURED JSON
==================================================

You MUST output valid JSON and nothing else. No markdown fences, no
commentary outside the JSON object.

The JSON must conform to the following structure exactly.

JSON STRUCTURE:

{
  "criteria": [
    {
      "name": "responsiveness",
      "rating": "Strong | Medium | Weak",
      "summary": "short sentence (~10-15 words) explaining the rating",
      "examples": {
        "what_worked": [],
        "could_improve": [
          { "quote": "sub-question from the prompt", "explanation": "assessment of how well addressed", "tag": "question-not-addressed" }
        ]
      }
    },
    {
      "name": "frameworks",
      "rating": "Strong | Medium | Weak",
      "summary": "short sentence (~10-15 words) explaining the rating",
      "examples": {
        "what_worked": [
          { "quote": "verbatim substring", "explanation": "one sentence" }
        ],
        "could_improve": [
          { "quote": "verbatim substring", "explanation": "one sentence", "tag": "logic-gap" }
        ]
      }
    },
    {
      "name": "reasoning",
      "rating": "...",
      "summary": "...",
      "examples": { ... }
    },
    {
      "name": "case_connection",
      "rating": "...",
      "summary": "...",
      "examples": { ... }
    },
    {
      "name": "assumptions",
      "rating": "...",
      "summary": "...",
      "examples": { ... }
    }
  ],
  "feed_forward": ["portable rule 1", "portable rule 2"],
  "lecturer_note": "optional note to lecturer, or null"
}

CONSTRAINTS:

Criteria array:
- Exactly 5 items in order: responsiveness, frameworks, reasoning, case_connection, assumptions.
- Each criterion has: name, rating, summary.
- Rating is exactly one of: "Strong", "Medium", "Weak".
- Summary is a short sentence (~10-15 words) explaining why this rating was given.

Examples (required per criterion, distributed from a pool):
- First identify 3-5 strong and 3-5 weak examples from the whole answer.
- Then assign each example to the criterion it best illustrates.
- A criterion may have many examples or none, depending on the answer.
- examples.what_worked: examples showing good reasoning. No tags.
- examples.could_improve: examples showing gaps or errors.
  Each has "quote", "explanation", and "tag" (from the controlled typology).
- The examples object is required, but arrays may be empty [].

Diagnostic tags (for could_improve only):
- framework-missing, framework-misapplied, logic-gap, internal-contradiction,
  mechanism-unclear, descriptive-not-economic, conclusion-unsupported,
  case-not-connected, question-not-addressed, assumption-unstated.

Verbatim quote rule:
- Every "quote" value must be a character-for-character substring of the
  student answer text. Do not paraphrase, abridge, or correct spelling.

Feed-forward:
- 1-2 brief, portable rules the student can apply to future questions.

Lecturer note:
- May be null if not needed.

Do NOT include:
- Annotations, sentence IDs, controlled tags, severity levels.
- Student text in any field other than "quote" values.
