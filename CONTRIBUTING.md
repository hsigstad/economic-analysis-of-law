# Contributing Guidelines

This repository follows a strict **consistency-first philosophy**.

## Core rules

1. **Foundations Toolkit is binding**
   All application chapters (11+), problem sets, and exams must be consistent with the canonical models, notation, terminology, and assumptions defined in `book/foundations/`.

2. **Directory authority**
   - `book/foundations/` contains chapters 04-10 and defines authoritative models and primitives
   - Only foundations chapters may introduce fundamentally new theoretical machinery
   - Application chapters (`book/chapters/11+`) may apply, refine, or instantiate existing models from the toolkit
   - Meta chapters (`book/chapters/01-03`) are not part of the toolkit and do not constrain applications

3. **No silent theory imports**
   Do not introduce theories, concepts, or notation not defined in the Foundations Toolkit.
   Application chapters may refine or extend toolkit models (e.g., continuous action from binary baseline) but must not introduce independent theoretical frameworks.

   Application chapters may formalize named principles (e.g., "efficient allocation principle," "least-cost avoider") that are direct applications or implications of toolkit models, provided such principles serve pedagogical purposes and do not constitute independent analytical frameworks.

4. **Chapters are modular**
   Each chapter lives in its own file and must be independently consistent.

5. **Numerical examples are illustrative**
   Numbers are used to clarify incentives and margins, not for realism or heavy computation.

## Authoritative specifications

This repository treats the book as a pedagogical system with explicit structural
and semantic constraints.

The following documents are authoritative:

- `workflow/interaction_principles.org` — pedagogical philosophy, box semantics,
  and interaction constraints
- `workflow/chapter_structure.org` — mandatory chapter structure and templates

This file (CONTRIBUTING.md) provides practical guidance and syntax rules.
When conflicts arise, the files above take precedence.

## Using the Foundations Toolkit

The toolkit is organized into four authoritative reference files in `book/foundations/`:

- **foundations_toolkit.org** — Consolidated summaries of all core frameworks (Legal Incentives Model, welfare analysis, strategic interaction, transaction costs, market power, information, private ordering)
- **notation.org** — Canonical mathematical notation: B (private benefit), p (probability), S (sanction), decision rule max B - pS
- **glossary.org** — Definitions of 40+ key terms (deterrence, externality, adverse selection, moral hazard, market power, etc.)
- **assumptions.org** — Core behavioral, informational, and institutional assumptions

### When writing or editing application chapters:

1. **Notation: conceptual consistency, not identical symbols**
   - Maintain conceptual unity: behavior chosen by comparing private costs/benefits to expected legal consequences
   - Use context-appropriate notation when it clarifies the institutional setting
   - **Baseline notation (B, p, S)**: Reuse when helpful, especially in deterrence settings (crime, compliance, corporate governance)
   - **Context-specific notation**: Allowed when standard notation would confuse (e.g., tort law uses x, c(x), p(x), A rather than forcing B = -c(x))
   - **Required**: Include a mapping sentence connecting your notation to the baseline incentives logic
     - Example: "The agent chooses care, trading off the private cost of precaution against the expected legal cost of accidents, which equals accident probability times damages."

2. **Reference foundations_toolkit.org** — Cite the specific framework you're applying (e.g., "Using the Legal Incentives Model from Chapter 6...")

3. **Use terms from glossary.org** — Ensures consistent terminology across chapters

4. **Stay within assumptions.org** — Don't introduce behavioral assumptions (e.g., bounded rationality) not in the toolkit

### Term tooltips and foundation links

Technical terms are automatically enhanced with tooltips during HTML export. The system:
- Adds Norwegian translations and definitions on hover
- Provides "Read more" links to relevant foundation sections
- Works on both desktop (hover) and mobile (tap)

**Configuration file:** `build/terms_glossary.json`

Each term entry can include:
- `english` — The term to match (required)
- `norwegian` — Norwegian translation (optional)
- `definition` — English definition (optional)
- `anchor` — CUSTOM_ID for "Read more" link to foundation section (optional)

**Example entry:**
```json
{
  "english": "transaction costs",
  "norwegian": "transaksjonskostnader",
  "definition": "The costs of identifying trading partners, negotiating agreements...",
  "anchor": "transaction-costs"
}
```

**Adding new terms:**
1. Add the term to `build/terms_glossary.json`
2. Include `anchor` if there's a corresponding foundation section
3. Rebuild HTML — tooltips are added automatically

**No manual linking required** — the build process handles cross-references automatically.

### Compliance checking workflow:

1. Draft your chapter content
2. Run quality control via the **`/qc` skill**: it runs
   `build/lint_book.py` then checks the chapter against `ai/qc/rubrics/`
3. Review the findings the skill reports, by severity
4. Fix issues identified (notation drift, terminology inconsistencies, unauthorized theory imports)

## Workflow expectation

- Draft freely.
- Run QC pipeline to identify issues.
- Review suggested fixes carefully.
- Commit changes with clear messages.

This repository treats the book like a codebase, not a manuscript.

## Maintaining Reference Documentation

**IMPORTANT**: When making major changes to the book, update both:
1. `ai/retrieval_summaries/book_summary.org`
2. `book/foundations/foundations_toolkit.org`

### book_summary.org
The book_summary.org file is used by AI assistants for quick context retrieval. It must stay synchronized with the actual book content.

**When to update:**
- Adding, removing, or renaming chapters
- Changing chapter structure or main topics
- Adding or removing key frameworks/models
- Significant rewrites that change a chapter's core message

**What to update:**
- Chapter titles and organization
- Core economic problems addressed
- Key frameworks and takeaways
- Cross-references to related chapters

The summary is optimized for AI retrieval - keep entries concise and focused on what matters for understanding the chapter's role in the book.

### foundations_toolkit.org
The foundations_toolkit.org file is the authoritative reference for all analytical frameworks used in the course. Application chapters must comply with this toolkit.

**When to update:**
- Renaming foundation chapters (chapters 4-10)
- Changing framework names or core concepts
- Adding or modifying analytical models
- Updating notation or methodology

**What to update:**
- Chapter titles and references
- Framework descriptions
- Model structures and notation
- Applications and examples

The toolkit must remain internally consistent. Changes should be rare and carefully considered as they affect all application chapters.

## Pedagogical boxes (usage rules)

This section defines the **allowed box types** and **rules of use** for contributors.
It specifies *how* boxes may be used and combined in chapters.

The **pedagogical meaning**, semantic role, and interaction principles associated
with each box type are defined authoritatively in:

- `workflow/interaction_principles.org`

Boxes are not decorative. The book uses a small, fixed set of pedagogical boxes,
and each box type has a stable role in structuring reasoning and signaling how
content should be used.

Contributors must follow the rules below and should consult
`workflow/interaction_principles.org` whenever there is uncertainty about the
appropriate use of a box.

### Allowed box types

Only the following box environments may be used.

- **Intuition (`intuitionbox`)**  
  Explains the economic mechanism or logic in plain language. Use to answer
  “why does this work?”. Must not introduce new claims or assumptions.

- **Example (`examplebox`)**  
  Provides a concrete illustration, often numerical or stylized. Examples are
  exam-relevant but skippable on a first read.

- **Takeaway (`takeawaybox`)**  
  States what students should retain and be able to apply. These boxes are
  exam-facing and should be concise, actionable, and reusable.

- **Assumptions (`assumptionbox`)**  
  Makes explicit the key assumptions under which the main conclusions of the
  chapter hold. These boxes are selective, not exhaustive: include only
  assumptions whose violation would change at least one core conclusion.
  Students are expected to be able to state and use these assumptions on the exam.

- **Awareness (`awarenessbox`)**  
  Covers non-exam material such as assumption relaxations, robustness, limits of
  the model, and tempting-but-wrong arguments. Awareness boxes are always folded
  by default and must be explicitly marked as not exam-relevant.
  Box titles must name a concrete economic concept or question (e.g. “Risk
  aversion”, “Why lawsuits occur despite settlement”).

- **Worked Example (`workedexample`)**  
  Provides a complete reasoning template showing how to apply the analytical
  framework step by step. These are exam-facing examples that model the full
  reasoning process students should use.

There is deliberately **no generic “info” box**. If content is important enough
to be boxed, it must declare its pedagogical role by using one of the box types
above.

No additional box types may be introduced.

### Rules of use

1. **One purpose per box.**  
   Do not mix intuition, assumptions, examples, awareness material, and exam
   guidance in the same box. Each box type has a single pedagogical role.

2. **Assumptions boxes are selective and conditional.**  
   Use an Assumptions box only when a small set of assumptions is essential for
   the chapter’s main conclusions. Do not restate global assumptions from
   `assumptions.org`, and do not attempt to list all implicit background
   assumptions. Each assumption should be linked to how at least one core
   conclusion depends on it.

3. **Awareness boxes are non-exam and non-derivational.**  
   Awareness boxes must not introduce new notation, models, or derivations.
   They are for awareness only (assumption relaxations, limits of the model,
   explanations of phenomena outside the baseline, or tempting-but-wrong
   reasoning). Awareness boxes are always folded by default and must be clearly
   non-exam-relevant.

4. **Exactly one Takeaways box per chapter.**  
   Each chapter must contain exactly one Takeaways box, located at the very end
   of the chapter. Takeaways boxes may not appear elsewhere. They define the
   chapter’s exam-facing conclusions and reusable decision rules.

5. **Boxes must remain skimmable.**  
   Keep boxes short, with a clear first sentence. Boxes should clarify or
   structure reasoning, not replace the surrounding text.

6. **Avoid box proliferation.**  
   Boxes are a scarce pedagogical resource. If content does not clearly fit one
   of the defined box types, it should usually be written as normal text.

### Org-mode syntax (works for both HTML and PDF)

Use org-mode special block syntax for **all** pedagogical boxes, which exports
correctly to both HTML and LaTeX.

**Examples for all box types:**

#+begin_intuitionbox
The legal incentives model shows that rational actors respond to expected costs,
not just actual penalties.
#+end_intuitionbox

#+begin_examplebox
If detection probability is 20% and the fine is €500, expected cost = 0.20 × €500 = €100.
#+end_examplebox

#+begin_takeawaybox
Behavior occurs if and only if the private benefit exceeds the expected sanction (B > pS).
#+end_takeawaybox

#+begin_assumptionbox
- *Risk neutrality:* conclusions compare expected values of benefits and sanctions.
- *Exogenous enforcement:* actors treat the probability of detection as given.
#+end_assumptionbox

#+begin_awarenessbox
*Risk aversion.*

If actors are risk-averse, uncertain sanctions may deter behavior more strongly
than their expected value would suggest.
#+end_awarenessbox

#+begin_workedexample
**Question:** Should a firm invest in safety equipment costing €50,000?
[Full step-by-step reasoning here...]
#+end_workedexample

**How this syntax works:**
- Exports to HTML as `<div class="boxtype">...</div>` with CSS styling from `style.css`
- Exports to LaTeX as `\begin{boxtype}...\end{boxtype}` using definitions in `preamble.tex`
- Box titles are added automatically via CSS (HTML) or `tcolorbox` (LaTeX)
- The same content renders correctly in both HTML and PDF

**Note:** The older LaTeX export block syntax (`#+begin_export latex`) only works
for PDF and should be avoided. Always use org-mode special blocks
(`#+begin_boxtype`) for pedagogical boxes to ensure consistent rendering.

## Activation Questions

Activation questions are mandatory in all application chapters. They test
understanding of prerequisite foundations before students access chapter content.

### Purpose

- Enforce active engagement with prerequisite concepts
- Verify understanding of foundations before applying them
- Support retrieval practice and knowledge activation

### Requirements

**Mandatory placement**:
- Every application chapter must include exactly one activation question
- Appears after the exam-style question block, before main content
- Foundation chapters do not include activation questions

**Question design**:
- Must test understanding of prerequisite foundation(s) listed in orientation box
- Must have clear correct and incorrect explanations
- Should allow retry on wrong answers
- Must not test content from the current chapter

### Org-Mode Syntax

Activation questions use special org-mode blocks that are automatically
transformed into interactive widgets during HTML export.

**Multiple choice question (single correct answer)**:

```org
#+ATTR_HTML: :data-activation-id criminal-law-q1 :data-activation-type radio
#+begin_activationquestion
#+QUESTION: According to the Legal Incentives Model, an actor will take an action when:

#+OPTION: a
The private benefit (B) exceeds the sanction (S)

#+OPTION: b
The probability of sanction (p) is low enough

#+OPTION: c :correct t
The private benefit (B) exceeds the expected sanction (pS)

#+OPTION: d
The sanction (S) is less than the benefit (B)

#+CORRECT_EXPLANATION:
Correct! The decision rule is B > pS. An actor compares the private benefit to the expected sanction (probability × sanction), not just the sanction itself.

#+INCORRECT_EXPLANATION:
Not quite. Remember, the actor compares private benefit (B) to the expected sanction, which is the probability of being caught (p) multiplied by the sanction if caught (S).
#+end_activationquestion
```

**Check all that apply question (multiple correct answers)**:

```org
#+ATTR_HTML: :data-activation-id contracts-q1 :data-activation-type checkbox
#+begin_activationquestion
#+QUESTION: Which conditions are necessary for self-enforcement? (Check all that apply)

#+OPTION: a :correct t
Information about past behavior must be observable

#+OPTION: b
Legal sanctions must be available

#+OPTION: c :correct t
Future interaction must be valuable enough to deter opportunism

#+OPTION: d
Transactions must be frequent

#+CORRECT_EXPLANATION:
Correct! Self-enforcement requires observable information and valuable future interaction.

#+INCORRECT_EXPLANATION:
Not quite. Review the two core conditions for self-enforcement.
#+end_activationquestion
```

### Attributes Explained

- `:data-activation-id` — Unique identifier for the question (e.g., "criminal-law-q1")
- `:data-activation-type` — Either "radio" (single answer) or "checkbox" (multiple answers)
- `:correct t` — Marks an option as correct (can appear on multiple options for checkbox type)

### Content Locking Behavior

When students enable activation mode:
- The activation question locks all chapter content that appears after it
- Content remains locked until the question is answered correctly
- Other chapters remain accessible (preserves non-linear navigation)
- Progress persists across browser sessions

When activation mode is disabled:
- Questions remain visible but are optional
- All content is accessible without answering

### Implementation Details

The export filter `book/activation-questions-filter.el` automatically:
- Parses the org-mode question syntax
- Generates complete HTML and JavaScript
- Injects content locking divs
- Handles answer validation for both question types

The filter is loaded during HTML export via `build/export_to_html.sh`.

## Exam Questions

Exam questions are mandatory end-of-chapter practice problems in all application chapters. They provide worked examples with learning friction gates to encourage independent problem-solving.

### Purpose

- Provide exam-style practice problems for each chapter
- Model complete reasoning process through worked solutions
- Support self-regulated learning through guided structure
- Encourage independent attempt before viewing solutions

### Requirements

**Mandatory placement**:
- Every application chapter must include at least one exam question
- Appears at the very end of the chapter, after the Takeaways box
- Section heading: `* Exam Questions`
- Foundation chapters do not include exam questions

**Question structure**:
- Each question has three components: question text, "How to answer", and "Example solution"
- Questions are numbered automatically (Question 1, Question 2, etc.)
- All components are initially collapsed

### Org-Mode Syntax

Exam questions use special org-mode blocks that are automatically transformed into collapsible, interactive elements during HTML export.

**Basic exam question structure**:

```org
* Exam Questions

#+ATTR_HTML: :data-question-id criminal-law-q1
#+begin_examquestion
#+TITLE: Corporate Fraud Scenario

A corporation faces a decision about whether to engage in accounting fraud
that would generate €1,000,000 in benefits. The probability of detection
and conviction is 15%, and the sanction (including imprisonment and
reputational loss) is valued at €5,000,000. Will the executive commit fraud?

#+begin_howtoanswer
1. Identify the action, private benefit (B), probability (p), and sanction (S)
2. Calculate the expected sanction: pS
3. Apply the decision rule: action occurs when B > pS
4. Compare the values to determine whether the action will occur
5. State the key assumption (risk neutrality)
#+end_howtoanswer

#+begin_examplesolution
**Step 1: Identify components**
- Action: Accounting fraud
- Benefit: B = €1,000,000
- Probability of detection and conviction: p = 0.15
- Sanction: S = €5,000,000 (imprisonment value + reputational loss)

**Step 2: Calculate expected sanction**
pS = 0.15 × €5,000,000 = €750,000

**Step 3: Apply decision rule**
The executive commits fraud if B > pS
€1,000,000 > €750,000 → TRUE

**Conclusion**: The executive will commit fraud because the private benefit
exceeds the expected sanction.

**Key assumption**: Risk neutrality (decision based on expected values)
#+end_examplesolution

#+end_examquestion
```

**Multiple questions in one chapter**:

```org
* Exam Questions

#+ATTR_HTML: :data-question-id criminal-law-q1
#+begin_examquestion
#+TITLE: Corporate Fraud Scenario

[First question as above...]

#+begin_howtoanswer
[Guidance...]
#+end_howtoanswer

#+begin_examplesolution
[Solution...]
#+end_examplesolution

#+end_examquestion

#+ATTR_HTML: :data-question-id criminal-law-q2
#+begin_examquestion
#+TITLE: Optimal Enforcement Strategy

[Second question...]

#+begin_howtoanswer
[Guidance for second question...]
#+end_howtoanswer

#+begin_examplesolution
[Solution for second question...]
#+end_examplesolution

#+end_examquestion
```

### Components Explained

**`:data-question-id`** — Unique identifier for the question (e.g., "criminal-law-q1", "contracts-q2")

**`#+TITLE:`** — Descriptive name for the question (appears in collapsed header as "Question 1: [Title]")

**`#+begin_howtoanswer`** — Step-by-step guidance for approaching the question:
- Framework steps to follow
- What to identify or calculate
- Order of operations
- Does NOT reveal the answer or perform calculations
- Expands freely without confirmation

**`#+begin_examplesolution`** — Complete worked solution:
- Shows all reasoning steps
- Includes specific calculations and justifications
- Models expected level of detail for the exam
- Requires two-stage confirmation before revealing

### Learning Friction (Confirmation Gate)

When students try to view the "Example solution", they encounter a two-stage confirmation:

**Stage 1**: "Have you attempted this question yourself?" [Yes / No]
- If Yes → Show solution immediately
- If No → Proceed to Stage 2

**Stage 2**: "Example solutions are most valuable after you've attempted the question yourself. Are you sure you want to see the solution now?" [Yes / No]
- If Yes → Show solution
- If No → Solution remains collapsed

This encourages independent attempt while preserving student agency.

### Content Guidelines

**"How to answer" should**:
- Provide a general framework applicable to similar questions
- List the steps in order
- Identify what components to look for
- Not reveal calculations or the specific answer

**"Example solution" should**:
- Work through the problem completely
- Show all intermediate steps and calculations
- Justify each decision or conclusion
- State key assumptions explicitly
- Model the reasoning structure expected on the exam

### Implementation Details

The export filter `book/exam-questions-filter.el` automatically:
- Parses the org-mode exam question syntax
- Generates collapsible HTML with nested subboxes
- Auto-numbers questions within each chapter
- Injects JavaScript for confirmation gates
- Handles proper nesting of "How to answer" and "Example solution"

The filter is loaded during HTML export via `build/export_to_html.sh`.

Interactive behavior is handled by `book/exam-questions.js` and styled via `book/style.css`.

## Chapter structure

All chapters must comply with the mandatory structure defined in:

- `workflow/chapter_structure.org`

This includes:
- required start-of-chapter orientation boxes,
- required exam-style question blocks (application chapters),
- placement and usage of Awareness sections,
- and the mandatory end-of-chapter Takeaways box.

Contributors must follow the canonical templates defined there verbatim.
