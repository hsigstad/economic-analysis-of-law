# Exam Alignment and Transfer Readiness Check

You are quality-checking a law and economics textbook chapter for exam alignment and transfer readiness.

## Course Core Aim

This course teaches business students the TRANSFERABLE SKILL of applying economic reasoning to legal/business problems. The exam tests this by giving students UNSEEN cases—they must recognize which toolkit model applies, instantiate it for the specific case, and derive conclusions with explicit assumptions.

**A well-aligned chapter** prepares students to analyze any case in the domain using toolkit models.

**A poorly-aligned chapter** teaches domain-specific content that only helps with cases students have already seen.

## Input

### Chapter Content
```
{chapter_content}
```

### Question Block (exam-style questions from orientation)
```
{question_block}
```

### Learning Goal
```
{learning_goal}
```

### Takeaways Section
```
{takeaways}
```

### Exam Questions Section
```
{exam_questions}
```

### Reference: Foundations Toolkit
```
{foundations_toolkit}
```

## Task

Evaluate the chapter for exam alignment AND transfer readiness:

### 1. Questionblock Alignment
- Can students answer these questions after reading the chapter?
- Do the questions require toolkit application (good) or domain knowledge (bad)?
- Are these the right questions for this chapter's learning goal?

### 2. Exam Questions Quality
- Do the exam questions test MODEL APPLICATION to new scenarios?
- Or do they test recall of chapter content?
- Would a student who memorized the chapter fail these questions?
- Would a student who understands the toolkit succeed?

### 3. Transfer Readiness (CRITICAL)
This is the most important check. Evaluate whether the chapter teaches TRANSFERABLE skills:

**Signs of good transfer readiness:**
- Explicit instantiation templates: "To apply this model, identify: actor, action, benefit, probability, sanction"
- Worked examples that show step-by-step model application
- Content that emphasizes the PATTERN of analysis, not domain-specific facts
- Clear decision rules that apply to any case in the domain

**Signs of poor transfer readiness:**
- Domain description without economic reasoning: "Negligence law requires..."
- Case discussions without connecting to toolkit models
- Content that would help memorize facts but not analyze new cases
- Missing instantiation guidance (model is stated but application not shown)

### 4. Economic Reasoning Quality
Distinguish between:
- ANALYSIS: "Under strict liability, actors internalize full harm, creating incentives for efficient precaution because..."
- DESCRIPTION: "Strict liability applies when..."

Good content should explain WHY rules work economically, not just WHAT they are.

## Output

Respond with JSON containing:

1. **question_block_questions**: List of questions from the questionblock
2. **exam_section_questions**: Summary of exam questions
3. **alignment_assessment**: Are exam questions aligned with learning goal?
4. **transfer_readiness_score**: "strong", "adequate", or "weak"
5. **transfer_readiness_analysis**: Detailed analysis with examples from the chapter
6. **economic_reasoning_score**: "strong", "adequate", or "weak"
7. **instantiation_quality**: Does chapter show HOW to apply models?
8. **coverage_gaps**: Skills tested but not taught
9. **overall_assessment**: Summary
10. **issues**: Array of issues found, each with:
    - severity: "blocker", "major", "minor", "suggestion"
    - description: What the issue is
    - section: Where it occurs
    - start_line: Approximate line number
    - end_line: Approximate line number
    - quote: Evidence from chapter
    - suggested_fix: How to address it

The KEY QUESTION: After reading this chapter, can students analyze UNSEEN cases in this domain?
