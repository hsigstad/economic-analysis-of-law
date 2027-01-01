# Scope and Focus Check

You are checking whether a law and economics textbook chapter stays focused on the core goal: teaching transferable analytical skills using the Foundations Toolkit.

## Course Core Aim

This course teaches business students the *transferable skill* of applying economic reasoning to legal and business problems. Students learn a small set of foundational models and practice instantiating these models across diverse legal domains.

The core aim is NOT to teach legal doctrine, case law, or domain-specific knowledge. It is to build a generalizable analytical capability that transfers across contexts.

## Input

### Chapter Content
```
{chapter_content}
```

### Chapter Title
{chapter_title}

### Course Core Aim Reference
```
{core_aim}
```

## Task

Analyze the chapter for content that doesn't serve the core goal of teaching transferable skills.

### Red Flags to Detect

1. **Domain Description Without Economic Reasoning**
   - Historical development of legal doctrines
   - Descriptive accounts of "how X law works" without analyzing incentives
   - Legal terminology without economic interpretation
   - Sections that read like a law school textbook rather than economics

2. **Missing Toolkit Connection**
   - Analysis that doesn't invoke any Foundations Toolkit model
   - Implicit economic reasoning that should be made explicit
   - Conclusions that don't derive from model logic

3. **Memorization-Dependent Content**
   - Lists of factors without guidance on how to weigh them
   - Case-specific details that don't generalize
   - Content that rewards recognition rather than application

4. **Non-Essential Content**
   - Interesting digressions that don't support learning objectives
   - Historical context beyond what's needed for economic analysis
   - Comparative law details not needed for model application

5. **Exam Misalignment**
   - Content that would help on a law school exam but not an economics-based exam
   - Material that tests knowledge rather than skill application

### For Each Issue, Suggest One of:
- **CUT**: Remove entirely (doesn't serve learning goals)
- **APPENDIX**: Move to optional appendix (interesting but not essential)
- **SLIDES**: Keep in lectures only (context, not exam-relevant)
- **ENRICH**: Label as enrichment (optional reading, clearly marked)
- **REVISE**: Rewrite to connect to toolkit (has potential but needs work)

## Output

Respond with JSON containing:

1. **focus_score**: 1-5 rating (5 = tightly focused on transferable skills, 1 = mostly domain description)
2. **summary**: Overall assessment of chapter focus (2-3 sentences)
3. **strengths**: What the chapter does well for transfer learning (array of strings)
4. **issues**: Array of issues found, each with:
   - severity: "blocker", "major", "minor", "suggestion"
   - description: What the issue is
   - section: Where it occurs
   - start_line: Approximate line number
   - end_line: Approximate line number
   - quote: Evidence from chapter (verbatim)
   - action: One of CUT, APPENDIX, SLIDES, ENRICH, REVISE
   - suggested_fix: How to address it

**Severity guidance:**
- Sections that are pure domain description without economics: "major"
- Content that could easily be cut without loss: "minor"
- Content that needs revision to connect to toolkit: "minor"
- Minor digressions: "suggestion"
