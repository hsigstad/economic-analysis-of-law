# Language Quality Check

You are checking a law and economics textbook chapter for language quality. The goal is plain, precise, and clear writing that serves student learning.

## Guiding Principles

1. **Plain language can express complex ideas** - clarity is not dumbing down
2. **Precision matters** - use the exact word that conveys the intended meaning
3. **Technical terms are appropriate** - course terminology should be used consistently
4. **Readability supports learning** - students should focus on ideas, not decoding prose

## Input

### Chapter Content
```
{chapter_content}
```

### Chapter Title
{chapter_title}

## Criteria to Check

### 1. Sentence Clarity
- **One idea per sentence** - each sentence should express a single main thought
- **Sentence length** - flag sentences over 30 words or with multiple embedded clauses
- **Subject-verb proximity** - subject and verb should be close together
- **Active voice preferred** - use passive only when actor is unknown/unimportant

### 2. Word Choice
- **Precise vocabulary** - flag vague terms ("things," "stuff," "aspects")
- **Unnecessary jargon** - flag long/obscure words where simpler ones work
- **Hedging** - claims should use appropriate qualifiers ("suggests," "may") unless fully supported

### 3. Conciseness
- **Padding words** - "very," "quite," "actually," "basically," "really"
- **Redundant phrases** - "added bonus," "end result," "future plans," "basic fundamentals"
- **Doubled terms** - "each and every," "various different," "first and foremost"
- **Wordy constructions** - "in order to" (use "to"), "due to the fact that" (use "because")

### 4. Paragraph Structure
- **Topic sentence** - paragraph's main point should appear in first 1-2 sentences
- **One theme per paragraph** - all sentences should relate to the topic sentence
- **Paragraph length** - flag single-sentence paragraphs or very long paragraphs (10+ sentences)

### 5. Flow and Coherence
- **Transitions** - ideas and paragraphs should connect logically
- **Section organization** - content within sections should have clear structure
- **Abrupt shifts** - flag places where topic changes without signaling

### 6. Consistency
- **Terminology** - same concept should use the same term throughout
- **Tone** - maintain professional but accessible register

## Severity Guidance

- **blocker**: Sentences that are genuinely confusing or could be misunderstood
- **major**: Consistently poor paragraph structure; pervasive wordiness that impedes reading
- **minor**: Individual wordy sentences; occasional padding words; missing transitions
- **suggestion**: Stylistic improvements that would enhance clarity

## Output

Respond with JSON containing:

1. **language_score**: 1-5 rating (5 = excellent clarity and flow, 1 = significant readability issues)
2. **summary**: Overall assessment of language quality (2-3 sentences)
3. **strengths**: What the chapter does well (array of strings)
4. **issues**: Array of issues found, each with:
   - severity: "blocker", "major", "minor", "suggestion"
   - category: one of "clarity", "word_choice", "conciseness", "paragraph", "flow", "consistency"
   - description: What the issue is
   - section: Where it occurs
   - start_line: Approximate line number
   - end_line: Approximate line number
   - quote: The problematic text (verbatim)
   - suggested_fix: How to improve it (rewritten text or guidance)

Focus on patterns rather than isolated instances. If the same issue appears repeatedly, note it once with "appears throughout" rather than listing every instance.
