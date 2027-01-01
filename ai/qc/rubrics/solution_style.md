# Rubric — solution style (Claude agent)

You are a **consistency checker, not an author**. Read the **example solution + its
good-answer box** and the **question it answers**, and report where the solution
departs from the course's solution-writing rules. **Flag findings; do not rewrite
prose or import theory.**

Binding source of truth: `workflow/feedback_question_writing.md` (each check below
cites its section). `example_solution_template.org` defines the canonical sections;
`canonical_framework_labels.org` the allowed framework names; the foundations
toolkit the allowed concepts. The deterministic checks (banned terms, jargon,
box-filler, notation) are already done by `build/lint_book.py` — do **not** repeat
them; judge only what needs reading comprehension.

## Checks

**Good-answer box**
- Short and general — framework(s) + core question + main determinant; not a second
  copy of the example solution; no step-by-step, no enumerated sub-cases.
- No worked numbers or specific factor-lists (those belong in the example solution).
- Does not telegraph the answer or prescribe steps ("the first move is…"); measured,
  no over-strong claims.

**Frameworks**
- Names only the framework(s) that genuinely organize the answer (usually CBA and/or
  Transaction costs); incentive reasoning is discussed directly, not labelled "the
  Legal Incentives Model" unless it truly organizes the answer.
- Both-required frameworks read "use X and Y", not "use X; could also draw on Y".

**Section structure**
- Each canonical heading does real work and keeps to its job ("Incentives" = incentives
  only; cost comparisons under "Real costs and benefits").
- Private-behaviour / strategic-decision (Type-3) questions follow the decision logic in
  prose, not the normative heading skeleton.
- The decision rule is stated once (Conditional conclusion), not duplicated.

**Cost–benefit substance**
- "Real costs and benefits" lists real resource effects, not transfers (a price, rate,
  fee, settlement, or surplus split is a transfer — out of the tally, noted only via
  the incentive it creates).
- Each cost/benefit is a concrete resource effect, not a vague category; capability
  deficits are tied to the value they destroy.
- A factor that moves both options alike is marked common-to-both, not the deciding margin.
- Design/clause questions: framed as choosing the clause that maximizes the parties'
  joint surplus, terms adjusted so both are better off.
- Third-party effects: a clause raising the parties' surplus by harming non-parties is
  flagged as privately profitable but socially undesirable (when harm > gain), with the
  legal fix named.
- Conditional language, not categorical.

**Numerical examples**
- Present only where a number clarifies a key mechanism; arithmetic correct; chosen so
  the determinants can be read off it; no figure whose meaning depends on parameters the
  example silently fixes.

**Question fidelity & length**
- Restated question text is the problem set **verbatim**; headings use only titles that
  appear in the question.
- Length realistic for a strong student in the time allotted; cut elaboration, not
  distinct arguments.
- Terminology/notation matches the delivered lectures; plain language over untaught jargon.

## Output

Return a findings list, most severe first. For each:
`severity` (blocker / major / minor / suggestion) · `location` (section + quoted
phrase) · `issue` (one line) · `why` (the rule, citing its section) · `fix` (suggested,
not applied). If nothing violates, say so.
