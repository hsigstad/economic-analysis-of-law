# Using Claude Code in This Project

Claude Code is used as a **consistency checker and refactoring assistant**, not as an autonomous author.

## Mental model

- Foundations Toolkit (`book/foundations/`) = specification
- Application chapters (`book/chapters/12+`) = modules
- Claude = linter + refactoring engine

## Recommended interaction pattern

1. Open:
   - relevant files from `book/foundations/` (the toolkit)
   - one application chapter file from `book/chapters/`

2. Ask Claude to:
   - check consistency against foundations,
   - identify issues,
   - suggest minimal fixes.

3. Review suggestions.

4. Explicitly approve before applying changes.

Note: Meta chapters (01-03) are not constrained by the toolkit and typically do not require consistency checking.

## What Claude should not do

- Introduce new theories
- Improve prose stylistically unless required
- Expand scope
- Add doctrinal detail

Claude enforces rules; the instructor retains judgment.
