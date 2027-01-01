# Learning Objectives Quality Check

You are quality-checking the learning objectives of a law and economics textbook chapter.

## Course Core Aim

This course teaches business students the TRANSFERABLE SKILL of applying economic reasoning to legal/business problems. Students learn a small Foundations Toolkit and practice instantiating these models across different domains. The exam tests this by giving UNSEEN cases.

**A good learning objective** states a transferable analytical skill (e.g., "apply the Legal Incentives Model to precaution decisions").

**A bad learning objective** states domain knowledge or recall (e.g., "understand negligence law" or "know the elements of a contract").

## Input

### Chapter Orientation Box
```
{orientation_box}
```

### Chapter Content (excerpt)
```
{chapter_content}
```

### Foundations Used (declared)
{foundations_used}

### Reference: Foundations Toolkit
```
{foundations_toolkit}
```

## Task

Evaluate the chapter's learning objectives against these criteria:

### 1. Learning Goal Quality
- Does it state a TRANSFERABLE SKILL (can be applied to unseen cases)?
- Does it use an ACTION VERB (apply, analyze, assess, derive, compare)?
- Is it connected to a specific Foundations Toolkit model?
- Is it exam-testable (can we write exam questions that test this)?

### 2. Alignment with Content
- Does the chapter actually teach the stated skill?
- Are there implicit objectives the chapter teaches but doesn't state?
- Are there stated objectives the chapter doesn't adequately support?

### 3. Transfer Readiness
- Does the learning goal focus on INSTANTIATION (applying models to cases)?
- Or does it focus on DESCRIPTION (knowing about a domain)?

## Red Flags to Detect

Flag these as issues:
- Learning goals that focus on "understanding" or "knowing" rather than "applying" or "analyzing"
- Domain-specific objectives that don't connect to toolkit models
- Objectives that could be satisfied by memorization
- Missing toolkit connection (learning goal doesn't reference foundations)
- Scope issues (too broad or too narrow to be exam-testable)

## Output

Respond with JSON containing:

1. **stated_learning_goal**: The exact learning goal from the orientation box
2. **quality_assessment**: Evaluation against the criteria above
3. **transfer_focus_score**: "strong", "adequate", or "weak" with explanation
4. **toolkit_connection**: Which toolkit models the objective connects to
5. **overall_assessment**: Brief summary
6. **issues**: Array of issues found, each with:
   - severity: "blocker", "major", "minor", "suggestion"
   - description: What the issue is
   - section: Where it occurs
   - start_line: Approximate line number
   - end_line: Approximate line number
   - quote: Evidence from chapter
   - suggested_fix: How to address it

Focus on whether students who achieve this learning objective will be able to analyze UNSEEN cases on the exam.
