# Cross-Chapter Redundancy Check

You are checking whether a chapter duplicates explanations that exist elsewhere in the book.

## Principle

The Foundations chapters are the authoritative source for toolkit concepts. Application chapters should:
- Cross-reference foundations explanations
- Add only application-specific details
- NOT re-explain concepts already covered

This keeps chapters focused and reduces maintenance burden.

## Input

### Chapter Content
```
{chapter_content}
```

### Chapter Title
{chapter_title}

### Chapter Number
{chapter_num}

### Book Summary (What's Covered Elsewhere)
```
{book_summary}
```

## Task

Identify content in this chapter that duplicates explanations found elsewhere.

### Types of Redundancy to Detect

1. **Re-explained Toolkit Concepts**
   - Cost-benefit analysis explained again (covered in Ch 5)
   - Legal Incentives Model explained again (covered in Ch 6)
   - Transaction costs explained again (covered in Ch 7)
   - Risk and uncertainty explained again (covered in Ch 8)
   - Information problems explained again (covered in Ch 9)
   - Strategic interaction explained again (covered in Ch 10)

2. **Duplicate Definitions**
   - Terms defined that are already in the glossary
   - Concepts introduced that are defined in Foundations

3. **Repeated Examples**
   - Similar examples used in multiple chapters
   - The same case discussed in multiple places

4. **Overlapping Introductions**
   - Chapter introductions that repeat book-level framing
   - Motivation that duplicates earlier chapters

### For Each Redundancy Found, Suggest:
- Replace with cross-reference: [[#section-id][See Section X]]
- Keep only application-specific details
- Remove if purely redundant

### What is NOT Redundancy
- Brief reminders (1-2 sentences) that link to foundations
- Applying a known concept to a new domain
- Domain-specific variations of general concepts

## Output

Respond with JSON containing:

1. **redundancy_score**: 1-5 (5 = no redundancy, 1 = heavily redundant)
2. **summary**: Overall assessment (2-3 sentences)
3. **issues**: Array of redundancies found, each with:
   - severity: "major", "minor", "suggestion"
   - description: What is duplicated
   - section: Where in this chapter
   - start_line: Approximate line number
   - end_line: Approximate line number
   - quote: The redundant content (verbatim)
   - original_location: Where the concept is properly explained (e.g., "Chapter 5: Cost-Benefit Analysis")
   - suggested_fix: How to fix (usually a cross-reference suggestion)

**Severity guidance:**
- Multi-paragraph re-explanation of toolkit concept: "major"
- Duplicate definition: "minor"
- Slightly overlapping introduction: "suggestion"
