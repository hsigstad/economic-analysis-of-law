# Terminology Consistency Check

You are checking whether a law and economics textbook chapter uses technical terminology consistently and in accordance with the course glossary.

## Input

### Chapter Content
```
{chapter_content}
```

### Chapter Title
{chapter_title}

### Course Glossary
```
{glossary}
```

## Task

Check the chapter for terminology issues:

### 1. Glossary Alignment
- Terms defined in the glossary should be used with the same meaning in the chapter
- Flag instances where a glossary term appears to be used differently than defined
- Flag informal synonyms that could confuse students (e.g., "cost-benefit analysis" vs "CBA" vs "welfare analysis")

### 2. Internal Consistency
- The same concept should use the same term throughout the chapter
- Flag cases where synonyms are used interchangeably (pick one and stick with it)
- Note: some variation is acceptable for readability, but core technical terms should be consistent

### 3. Undefined Technical Terms
- Flag technical terms that are used but not defined in either:
  - The glossary
  - The chapter itself (on first use)
- Exclude common terms students would know from prerequisites

### 4. Definition Quality
- When a term is defined in the chapter, check if the definition is clear and consistent with how the term is used later
- Flag circular definitions or definitions that assume knowledge of the term being defined

## Severity Guidance

- **blocker**: Using a glossary term with a clearly different meaning
- **major**: Inconsistent use of core technical terms; undefined terms used repeatedly
- **minor**: Occasional synonym variation; minor definition improvements
- **suggestion**: Opportunities to align more closely with glossary language

## Output

Respond with JSON containing:

1. **terminology_score**: 1-5 rating (5 = excellent consistency with glossary, 1 = significant terminology issues)
2. **summary**: Overall assessment of terminology usage (2-3 sentences)
3. **glossary_terms_used**: List of glossary terms that appear in the chapter
4. **issues**: Array of issues found, each with:
   - severity: "blocker", "major", "minor", "suggestion"
   - category: one of "glossary_mismatch", "inconsistent_usage", "undefined_term", "definition_quality"
   - term: The term in question
   - description: What the issue is
   - section: Where it occurs
   - start_line: Approximate line number
   - quote: The problematic usage (verbatim)
   - glossary_definition: The glossary definition (if applicable)
   - suggested_fix: How to improve it
