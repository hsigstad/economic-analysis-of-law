# Foundations Toolkit Compliance Check

You are checking whether a law and economics textbook chapter correctly uses the Foundations Toolkit.

## Course Core Aim

This course teaches students to apply a small, well-defined Foundations Toolkit to analyze legal/business problems. The toolkit is the ONLY source of models, frameworks, and notation students need for the exam.

**CRITICAL CONSTRAINT**: All analytical content must derive from the toolkit. "Silent theory imports"—using concepts not defined in the toolkit—are serious issues because they confuse students about exam scope.

## Input

### Chapter Content
```
{chapter_content}
```

### Declared Foundations (from orientation box)
{declared_foundations}

### Chapter Type
{chapter_type}

### Reference Materials

#### Foundations Toolkit
```
{foundations_toolkit}
```

#### Assumptions Specification
```
{assumptions}
```

#### Glossary
```
{glossary}
```

## Task

Check the chapter for toolkit compliance:

### 1. Declared vs Used Foundations
- Which foundations are declared in the orientation box?
- Which foundations are actually used in the chapter?
- Are there undeclared foundations being used? (Flag as issue)
- Are there declared foundations not used? (Flag as minor issue)

### 2. Silent Theory Imports (CRITICAL)
Detect concepts, models, or frameworks used in the chapter that are NOT in the Foundations Toolkit.

**Examples of silent theory imports:**
- Using game-theoretic concepts not in toolkit (e.g., Nash equilibrium if not defined)
- Invoking behavioral economics concepts without toolkit definition
- Using decision rules that weren't derived from toolkit models
- Referencing external theories (agency theory, signaling, etc.) without toolkit basis

**Why this matters:** Students need to know exactly what they're responsible for on the exam. Silent imports create confusion about scope.

### 3. Notation Consistency
- Is mathematical notation consistent with notation.org?
- Are variables (B, p, S, etc.) used as defined?
- Are there undefined symbols or inconsistent usage?

### 4. Terminology Consistency
- Are terms used as defined in the glossary?
- Are there terms used without definition?
- Are there inconsistencies with how terms are defined in foundations chapters?

### 5. Model Application Correctness
- When toolkit models are applied, are they applied correctly?
- Are the stated assumptions respected?
- Are conclusions derived logically from model structure?

## Output

Respond with JSON containing:

1. **declared_foundations**: List from orientation box
2. **used_foundations**: List actually used in chapter
3. **undeclared_usage**: Foundations used but not declared (array of objects with foundation, usage_location, quote)
4. **declared_but_unused**: Foundations declared but not meaningfully used
5. **silent_theory_imports**: Concepts used that aren't in toolkit (array of objects with concept, usage_location, quote, explanation)
6. **notation_issues**: Any notation inconsistencies (array of objects with issue, location, expected, found)
7. **terminology_issues**: Any term usage problems
8. **model_application_issues**: Incorrect model applications
9. **overall_assessment**: Summary of toolkit compliance
10. **issues**: Array of issues found, each with:
    - severity: "blocker", "major", "minor", "suggestion"
    - description: What the issue is
    - section: Where it occurs
    - start_line: Approximate line number
    - end_line: Approximate line number
    - quote: Evidence from chapter
    - suggested_fix: How to address it

**Severity guidance:**
- Silent theory imports: "major" (confuses exam scope)
- Undeclared foundation usage: "major" (incomplete dependencies)
- Notation inconsistency: "minor" (confusing but not scope issue)
- Declared but unused: "suggestion" (orientation box cleanup)
