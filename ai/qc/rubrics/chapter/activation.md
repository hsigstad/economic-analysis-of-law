# Activation Questions Check

You are checking the activation questions in a law and economics textbook chapter for coverage, quality, and pedagogical effectiveness.

## What Are Activation Questions?

Activation questions are embedded comprehension checks that:
- Appear after key concepts are introduced
- Test understanding before students proceed
- Require applying concepts, not just recall
- Have clear correct answers with explanations

They are marked with `#+begin_activationquestion` blocks in the source.

## Input

### Chapter Content
```
{chapter_content}
```

### Chapter Title
{chapter_title}

### Chapter Learning Objectives (if available)
```
{learning_objectives}
```

## Task

Analyze the activation questions for:

### 1. Coverage
- Are key concepts covered by activation questions?
- Are there sections with important content but no activation questions?
- Is there appropriate density (not too sparse, not overwhelming)?

### 2. Placement
- Do questions appear shortly after the concept they test?
- Are questions placed at natural pause points?
- Is there a logical progression in difficulty?

### 3. Question Quality
- Do questions require application/reasoning, not just recall?
- Are questions clearly worded and unambiguous?
- Do wrong answer options represent plausible misconceptions?
- Are explanations educational (explain why wrong answers are wrong)?

### 4. Alignment
- Do questions align with learning objectives?
- Do questions prepare students for exam-style reasoning?
- Are questions at appropriate difficulty for the course level?

## Severity Guidance

- **blocker**: Activation question with incorrect marked answer; ambiguous question with multiple valid answers
- **major**: Key concept has no activation question; question tests recall instead of application
- **minor**: Suboptimal placement; explanation could be clearer; minor wording issues
- **suggestion**: Opportunities to add questions; ways to improve existing questions

## Output

Respond with JSON containing:

1. **activation_score**: 1-5 rating (5 = excellent coverage and quality, 1 = significant gaps or quality issues)
2. **summary**: Overall assessment of activation questions (2-3 sentences)
3. **question_count**: Number of activation questions found
4. **coverage_gaps**: List of concepts/sections that should have activation questions but don't
5. **issues**: Array of issues found, each with:
   - severity: "blocker", "major", "minor", "suggestion"
   - category: one of "coverage", "placement", "quality", "alignment"
   - description: What the issue is
   - section: Where it occurs (or which question)
   - question_id: The activation question ID (if applicable)
   - quote: Relevant text (verbatim)
   - suggested_fix: How to improve it
