# Workflow and Quality Control

This directory contains tools and processes for maintaining consistency, quality, and pedagogical standards throughout the course materials.

**Note:** The master task list for course development is maintained in **TODO.org** in the repository root. This file organizes ~60 tasks across categories including content enhancement, quality control, exam questions, and AI-friendly structure improvements.

## Checklists

### pedagogical_checklist.org
**Purpose:** Evaluate pedagogical quality and teaching effectiveness of book chapters

**Criteria:**
- **Assumptions and counterfactuals** - Make assumptions explicit, include counterfactuals
- **Normative neutrality** - Separate efficiency from fairness and legality
- **Professional relevance** - Include business-facing scenarios and practical questions
- **Modularity** - Structure chapters for standalone use with clear learning objectives
- **Toolkit signposting** - Explicitly reference and reuse core frameworks

**Use:** Review chapters during development to ensure they meet pedagogical standards and prepare students for professional application.

### consistency_checklist.org
**Purpose:** Verify per-chapter compliance with Foundations Toolkit

**Checks:**
- Uses only canonical models
- Uses canonical notation
- Uses canonical terminology
- Makes assumptions explicit
- Avoids normative drift
- Numerical examples are illustrative
- Prepares students for exam-style reasoning

**Use:** Apply to each chapter to ensure consistency with the Foundations Toolkit.

### release_checklist.org
**Purpose:** Pre-publication quality gate

**Requirements:**
- Foundations Toolkit finalized and frozen
- All chapters pass compliance checks
- Notation and glossary consistent
- Numerical examples reviewed
- Exam philosophy matches book pedagogy
- AI prompts tested
- Drafts and deprecated material archived
- CHANGELOG updated

**Use:** Must be completed before publishing or sharing course materials.

## Quality Control

Quality control is Claude-native — run the **`/qc` skill**.
It runs the deterministic `build/lint_book.py` first, then checks the chapter against
the rubrics in `ai/qc/rubrics/` (one Claude agent per rubric) and reports findings by
severity.

**Aspects checked:**
- `structure` - Chapter structure compliance (deterministic)
- `learning` - Learning objectives quality
- `exam` - Exam alignment and transfer readiness
- `foundations` - Foundations Toolkit usage

See `ai/qc/README.md` for full documentation.

## Templates

The workflow includes three templates for creating exam questions with consistent structure:

### exam_question_file_template.org
**Purpose:** Complete file structure template for exam question files

**Defines:**
- File-level properties (chapters, source, topics, type)
- Critical placement rules (#+TITLE MUST be inside examquestion block)
- Question ID format for chapter.number display
- Complete file structure from properties to end tag
- Common errors and fixes

**Use:** Copy this template when creating new exam question files to ensure they compile correctly and display properly.

### what_good_answer_includes_template.org
**Purpose:** Guidance for writing the "What a Good Answer Should Contain" section

**Specifies:**
- Single paragraph format (not bullet points)
- Question-specific guidance (not general exam advice)
- Required elements: framework, actors, comparisons, determinants
- Recommended phrasing patterns
- Examples across different question types

**Use:** Follow this template when writing the `#+begin_goodanswer` block.

### example_solution_template.org
**Purpose:** Guiding structures for example solutions

**Defines:**
- Core reasoning grammar (6 logical moves underlying strong answers)
- Template A: Ex Ante Incentive Design (Type 2 questions—contracts, governance)
- Template B: Legal Rules and Interpretation (Type 1 questions)
- When NOT to use templates (Type 3 strategic behavior questions)
- Flexibility guidance (headings may be merged, reordered, or omitted)

**Use:** Follow these structures for the `#+begin_examplesolution` block. Templates are pedagogical scaffolding, not rigid checklists.

### feedback_question_writing.md
**Purpose:** Accumulated instructor preferences for writing exam-style questions and solutions

**Covers:**
- Guidelines should describe expected reasoning, not prescribe steps
- Questions must not name which framework to use
- Terminology must match lectures actually delivered
- Questions should not pre-assume motivations students should derive
- Use precise labels for non-compliance scenarios
- Framing the deterrence framework outside criminal law contexts
- Include Norwegian translations on first mention
- Question ordering should follow logical dependence

**Use:** Consult when writing or reviewing any exam-style question (exams, problem sets, book questions). This is a living document — update it when new preferences emerge.

## Reference Documents

### course_boundaries.org
**Purpose:** Define the conceptual boundaries of the course—what is NOT covered

**Specifies:**
- Economic frameworks explicitly avoided (Pareto, Kaldor-Hicks, formal game theory, mechanism design, etc.)
- Preferred language and framing ("real costs and benefits" vs. efficiency labels)
- Modeling conventions and assumptions (rationality, risk neutrality, ex ante analysis)
- Numerical example standards (simple, pedagogical, round numbers)
- How to handle boundary cases

**Use:** Consult when writing example solutions, generating AI content, or checking whether a concept belongs in the course.

### interaction_principles.org
**Purpose:** Define pedagogical principles and constraints for interactive elements

**Specifies:**
- Core pedagogical stance (commitment before explanation, model instantiation)
- Box semantics (Assumptions, Awareness, Worked examples, Examples, Intuition, Takeaways)
- Activation questions and exam questions structure
- Visibility and depth rules
- Scope discipline

**Use:** Consult when designing or reviewing interactive elements, boxes, and chapter structure.

## Usage Documentation

- **claude_code_usage.md** - How to use Claude Code as a consistency checker and refactoring assistant
- **prompt_pipeline.md** - Overview of the prompt-based quality control workflow

## Philosophy

This repository treats the course materials like a codebase:
- Checklists ensure quality standards
- Prompts automate consistency verification
- The Foundations Toolkit is the "specification"
- Chapters are "modules" that must comply
- Claude Code acts as linter and refactoring engine
