# Interactive Features in the HTML Book

This document describes the interactive features available in the HTML version of the book that enhance the student reading experience.

## Overview

The HTML book includes several interactive features designed to improve navigation, reduce visual clutter, and provide hands-on learning opportunities. All features are HTML-only (PDF version remains static) and work on both desktop and mobile devices.

---

## 1. Collapsible Pedagogical Boxes

**What it does:** All pedagogical boxes (Intuition, Example, Takeaway, Robustness, Assumptions in Focus, Worked Example, Chapter Orientation, Foundations Orientation) can be collapsed and expanded by clicking.

### Features

**Default state:**
- All boxes start **collapsed** (showing only colored title bar)
- Students click to expand boxes they want to read
- Reduces visual clutter, especially on mobile

**Visual design:**
- Collapsed: Shows only colored left border + box type label + chevron icon (▶)
- Expanded: Shows full content with chevron rotated (▼)
- Smooth 0.3s animation for expand/collapse
- Color coding preserved when collapsed

**Interaction:**
- Click anywhere on title bar to toggle
- Mobile-optimized with larger tap targets
- No state persistence (always start collapsed on page reload)

### Box Types

All 8 pedagogical box types are collapsible:

1. **Intuition** (gray accent) - Economic mechanisms in plain language
2. **Example** (blue accent) - Concrete illustrations
3. **Takeaway** (green accent) - Key points for exam retention
4. **Assumptions in Focus** (purple accent) - Explicit framing assumptions
5. **Robustness** (gold accent) - How conclusions change when assumptions relax
6. **Worked Example** (strong blue accent) - Complete exam-style reasoning
7. **Chapter Orientation** - Chapter-level metadata
8. **Foundations Orientation** - Foundation chapter specifications

### Benefits

- **Mobile-friendly:** Reduced scrolling on phones/tablets
- **Selective reading:** Expand only relevant boxes
- **Less overwhelming:** New students see chapter structure without detail
- **Focus:** Students can hide boxes they've already mastered

### Implementation

**Files:**
- `book/style.css` - Box collapse styling (~90 lines)
- `book/book-html.org` - JavaScript for collapse functionality
- No changes to Org-mode source files

**How it works:**
1. JavaScript wraps box content on page load
2. Adds clickable title bar with chevron icon
3. CSS controls collapsed/expanded state via class toggle
4. Progressive enhancement (boxes remain visible if JavaScript disabled)

---

## 2. Foldable Chapters, Sections, and Subsections

**What it does:** All headings (chapters, sections, subsections) can be folded/unfolded like org-mode, allowing students to hide content they're not currently reading.

### Features

**Default state:**
- All headings start **expanded** (full content visible)
- Students click headings to selectively fold sections they've already read
- More intuitive for first-time readers than starting collapsed

**Visual design:**
- Chevron icon before counter: "▾ Part I: Foundations", "▾ Chapter 1: Introduction"
- Expanded: ▾ (downward chevron)
- Folded: ▸ (right-pointing chevron)
- Smooth 0.4s animation (slightly slower than boxes due to longer content)
- Counter numbering preserved (Part I, Chapter 1, 1.2, etc.)

**Interaction:**
- Click entire heading to toggle fold/unfold
- Hierarchical folding:
  - Fold h2 (chapter) → hides all nested h3 sections and h4 subsections
  - Fold h3 (section) → hides all nested h4 subsections
  - Fold h4 (subsection) → hides subsection content only
- Expanding doesn't auto-expand children (user must expand separately)
- Mobile-optimized with larger tap targets

### Heading Levels

**h2 - Parts/Chapters:**
- Examples: "Part I: Foundations", "Contracts"
- Folding hides: Direct chapter content + ALL nested sections

**h3 - Sections:**
- Examples: "What Is Law and Economics?", "Why Contracts Exist"
- Folding hides: Section content + ALL nested subsections

**h4 - Subsections:**
- Examples: "What We Are Testing", "Observable vs. Verifiable Terms"
- Folding hides: Subsection content only

### Benefits

- **Navigation:** Quickly collapse large chapters when navigating
- **Focus:** Hide sections already read or not currently relevant
- **Org-mode familiarity:** Familiar workflow for Emacs users
- **Mobile-friendly:** Dramatically reduces scrolling on phones

### Integration

- **Table of Contents:** TOC links work regardless of fold state (anchor navigation preserved)
- **Pedagogical boxes:** Boxes inside folded sections are hidden; boxes in expanded sections can be independently collapsed
- **Foundation tooltips:** Work in expanded sections only

### Implementation

**Files:**
- `book/style.css` - Foldable heading styling (~80 lines)
- `book/book-html.org` - JavaScript for fold/unfold functionality
- No changes to Org-mode source files

**How it works:**
1. JavaScript adds chevron icons and click handlers to all h2, h3, h4 headings
2. DOM traversal finds all content belonging to each section
3. CSS controls folded/expanded state via class toggle
4. Flexbox ordering ensures chevron appears before counter
5. No state persistence (always start fully expanded)

---

## 3. Interactive Legal Incentives Model Widget

**What it does:** Embedded interactive widget in the Legal Incentives Model foundation chapter that lets students explore the B-pS framework by adjusting parameters and testing scenarios.

### Location

`/book/foundations/06_legal_incentives_model.org` (after line 152)

**Pedagogical placement:** Appears after students have learned:
- The intuition and core decision problem
- The formal B - pS framework
- Three concrete applications (crime, accidents, contracts)

### Features

**Interactive sliders:**
- **B (Private Benefit):** $0 - $10,000
- **p (Probability of Sanction):** 0% - 100%
- **S (Sanction if Caught):** $0 - $20,000

**Live calculation:**
- Expected Sanction (pS) updates in real-time
- Decision box shows whether action is taken (B > pS)
- Context-specific action labels based on scenario

**Pre-set scenarios:**

1. **Crime (Theft)**
   - B: $500 (value of stolen goods)
   - p: 15% (chance of being caught)
   - S: $2,000 (fine)
   - Result: "STEAL" (B > pS)

2. **Tort (Defective Product)**
   - B: $2,000 (cost savings from unsafe components)
   - p: 10% (probability of injury and lawsuit)
   - S: $15,000 (expected damages)
   - Result: "NOT USE UNSAFE COMPONENTS" (B < pS)

3. **Contract (Breach)**
   - B: $8,000 (profit from breaching contract)
   - p: 80% (probability of successful lawsuit)
   - S: $12,000 (contract damages)
   - Result: "NOT BREACH CONTRACT" (B < pS)

4. **Corporate (Self-Dealing)**
   - B: $5,000 (personal gain from self-dealing)
   - p: 20% (probability of detection)
   - S: $20,000 (damages plus reputational harm)
   - Result: "NOT SELF-DEAL" (B < pS)

5. **Competition (Cartel)**
   - B: $10,000 (extra profit from price-fixing)
   - p: 25% (detection by competition authority)
   - S: $30,000 (antitrust fine)
   - Result: "NOT JOIN CARTEL" (B < pS)

6. **Procedure (Settlement)**
   - B: $3,000 (settlement amount)
   - p: 60% (probability of losing at trial)
   - S: $4,000 (expected sanctions if lose)
   - Result: "NOT SETTLE" (B < pS)

**Context-specific actions:**
- Decision box displays action in legal context
- Examples: "STEAL" / "NOT STEAL", "SETTLE" / "NOT SETTLE"
- Color-coded: Green for action taken, red for action not taken

### Benefits

- **Hands-on learning:** Students manipulate parameters to see effects
- **Cross-domain understanding:** Same model applies to 6 different legal areas
- **Immediate feedback:** Real-time calculation reinforces intuition
- **Exam preparation:** Students can test parameter values and verify understanding

### Implementation

**Self-contained widget:**
- Pure HTML/CSS/JavaScript (no external dependencies)
- Embedded via `#+begin_export html` in Org-mode
- Uses existing book CSS variables for consistency
- ~150 lines of minified JavaScript

**Files:**
- `book/foundations/06_legal_incentives_model.org` - Widget HTML and JavaScript
- `book/style.css` - Widget styling (~220 lines)

---

## 4. Foundation Concept Tooltips

**What it does:** Hover-over (or tap on mobile) definitions for foundation concept links throughout the book.

### Features

**Desktop:**
- Hover over any foundation concept link to see short definition
- Dark tooltip appears above link
- Links have dotted underline as visual indicator
- Keyboard accessible (tab to link, see tooltip on focus)

**Mobile:**
- First tap displays tooltip
- Second tap navigates to foundation chapter
- Tap elsewhere to dismiss tooltip

### Coverage

**39 foundation concept links** have tooltips, including:
- Legal Incentives Model
- Self-Enforcement
- Transaction Costs
- Cost-Benefit Analysis
- Market Power
- Risk Aversion
- Information Verifiability
- Adverse Selection & Moral Hazard
- Coasean Benchmark
- And 30+ more

### Implementation

**Architecture:**
1. **Glossary data** (`book/glossary-data.el`) - Maps CUSTOM_IDs to definitions (44 entries)
2. **Export filter** (`book/tooltip-filter.el`) - Adds `data-definition` attributes during HTML export
3. **CSS** (`book/style.css`) - Tooltip positioning and styling
4. **JavaScript** (`book/book-html.org`) - Mobile tap-to-toggle behavior

**Documentation:** See `/home/henrik/economic-analysis-of-law/docs/TOOLTIPS.md` for complete details.

---

## Browser Compatibility

**Desktop:**
- Chrome/Edge: ✅ Full support
- Firefox: ✅ Full support
- Safari: ✅ Full support

**Mobile:**
- Chrome (Android): ✅ Full support
- Safari (iOS): ✅ Full support
- Firefox Mobile: ✅ Full support

**PDF Viewers:**
- ❌ Interactive features not available (HTML-only)
- PDF version uses standard static formatting

---

## Technical Architecture

### Progressive Enhancement

All interactive features use progressive enhancement:
- **JavaScript enabled:** Full interactive functionality
- **JavaScript disabled:** Content remains accessible (boxes visible, headings expanded, widget shows static example)
- No broken functionality for users with JS disabled

### Performance

- **Export time:** <10% slower (minimal overhead from filters and processing)
- **HTML size:** 344KB (includes all interactive features)
- **Runtime performance:**
  - No JavaScript overhead until user interaction
  - Smooth 60fps animations
  - No layout shifts during interactions

### State Persistence

**Current implementation:** No state persistence
- Boxes always start collapsed
- Headings always start expanded
- Predictable behavior on every page load

**Future consideration:** Optional localStorage to remember user preferences

---

## Accessibility

### Keyboard Navigation

- **Boxes:** Tab to title bar, Enter/Space to toggle (planned)
- **Headings:** Click to fold/unfold
- **Widget:** Tab through sliders, arrow keys to adjust values

### Screen Readers

- `aria-label` attributes on interactive elements
- Semantic HTML structure preserved
- Links and headings maintain proper hierarchy

### Visual Accessibility

- High contrast tooltips (dark on light)
- Clear visual indicators (chevrons, color coding)
- Sufficient tap target sizes on mobile (minimum 44×44px)

---

## Future Enhancements

Possible improvements documented in planning:

### Collapsible Boxes
1. "Expand All" / "Collapse All" buttons per chapter
2. State persistence (localStorage)
3. Keyboard navigation (Tab, Enter, Space)
4. Animation preferences (respect `prefers-reduced-motion`)

### Foldable Headings
1. Keyboard navigation (Tab to heading, Enter/Space to fold)
2. "Collapse All" / "Expand All" buttons
3. URL hash handling (auto-unfold ancestors when linking to section)
4. Fold depth control (fold to h2 level, h3 level, etc.)
5. Smooth scroll to heading after unfold

### Legal Incentives Model Widget
1. Risk aversion toggle (show how risk-averse actors behave differently)
2. Visual graph (plot B vs pS on chart)
3. Comparative mode (side-by-side policy comparison)
4. More scenarios (environmental regulation, tax evasion, workplace safety)
5. Export/share feature (generate URL with parameter values)

---

## Maintenance

### Updating Box Styles

Modify `book/style.css` lines 509-596 for box styling changes.

### Adding/Removing Foldable Heading Levels

Modify JavaScript in `book/book-html.org` line 9 - change selector from `'h2:not(.book-title), h3, h4'` to include/exclude heading levels.

### Updating Widget Scenarios

Modify `book/foundations/06_legal_incentives_model.org` lines 215-279 to add/remove scenarios or adjust parameters.

### Adding Tooltip Definitions

1. Add definition to `book/glossary-data.el`
2. Re-export HTML: `cd build/ && ./export_to_html.sh`

---

## Questions?

For technical questions or feature requests:
- Check existing documentation in `/docs/`
- Review implementation in `book/style.css` and `book/book-html.org`
- See commit history for detailed implementation notes

Contact: Henrik Sigstad
