# Foundation Concept Tooltips

This feature adds hover-over definitions for foundation concept links in the HTML version of the book.

## What It Does

When students read the book online, they can hover over (or tap on mobile) links to foundation concepts to see a short definition without navigating away from their current chapter.

**Example**: Hovering over "Legal Incentives Model" shows:
> "A framework for analyzing how legal rules affect behavior by comparing private benefits against expected sanctions (probability × magnitude)."

## Features

### Desktop HTML
- **Hover to show**: Move mouse over any foundation concept link
- **Visual indicator**: Links have a dotted underline
- **Dark tooltip**: Appears above the link with definition
- **Keyboard accessible**: Tab to link, see tooltip on focus

### Mobile HTML
- **Tap to show**: First tap displays the tooltip
- **Tap to navigate**: Second tap goes to the foundation chapter
- **Tap elsewhere**: Dismisses the tooltip

### PDF
- Currently **HTML-only feature**
- PDF version uses standard links to foundation chapters
- (PDF tooltips don't work due to Org-mode LaTeX export limitations)

## Current Coverage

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

## How It Works

### Architecture

1. **Glossary data** (`book/glossary-data.el`)
   - Maps CUSTOM_IDs to short definitions
   - 44 foundation concepts defined
   - Source of truth for all tooltips

2. **Export filter** (`book/tooltip-filter.el`)
   - Runs during Org-mode HTML export
   - Intercepts links to foundation concepts
   - Adds `class="foundation-term"` and `data-definition` attribute

3. **CSS styling** (`book/style.css`)
   - Tooltip positioning and appearance
   - Desktop hover and mobile tap states
   - Responsive positioning for small screens

4. **JavaScript** (`book/book-html.org`)
   - Mobile tap-to-toggle behavior
   - Dismisses tooltips when tapping elsewhere

5. **Build integration** (`build/export_to_html.sh`)
   - Automatically loads filter during export
   - No manual steps needed

### Data Flow

```
Chapter files (*.org)
  └─> Contains [[#custom-id][Display Text]] links
       └─> Org export (with tooltip filter loaded)
            └─> HTML: <a class="foundation-term" data-definition="...">Display Text</a>
                 └─> CSS: Styles the tooltip bubble
                      └─> JS: Handles mobile tap behavior
```

## Adding New Terms

To add a tooltip for a new foundation concept:

1. **Add definition to `book/glossary-data.el`:**
   ```elisp
   ("new-concept-id"
    "Short 1-2 sentence definition suitable for tooltips.")
   ```

2. **Re-export the HTML:**
   ```bash
   cd build/
   ./export_to_html.sh
   ```

That's it! The tooltip will automatically appear on all links to `#new-concept-id`.

## Updating Definitions

1. Edit the definition in `book/glossary-data.el`
2. Re-export: `./export_to_html.sh`

**Note**: Keep definitions concise (1-2 sentences, ~50-100 words). Longer explanations should stay in the foundation chapters.

## Browser Compatibility

**Desktop:**
- Chrome/Edge: ✅ Full support
- Firefox: ✅ Full support
- Safari: ✅ Full support

**Mobile:**
- Chrome (Android): ✅ Tap-to-toggle works
- Safari (iOS): ✅ Tap-to-toggle works
- Firefox Mobile: ✅ Works

**PDF Viewers:**
- ❌ Not supported (HTML-only feature)
- Use foundation chapter links in PDF version

## Technical Details

### File Structure

**New files:**
- `book/glossary-data.el` - Term definitions (44 entries)
- `book/tooltip-filter.el` - Org-mode export filter

**Modified files:**
- `build/export_to_html.sh` - Loads filter during export
- `build/export_to_pdf.sh` - Loads filter (ready for future PDF support)
- `book/style.css` - ~100 lines of tooltip CSS
- `book/book-html.org` - Mobile JavaScript
- `book/preamble.tex` - pdfcomment package (for future use)

### CSS Selectors

- `.foundation-term` - Applied to all links with tooltips
- `.foundation-term::after` - The tooltip bubble
- `.foundation-term::before` - The tooltip arrow
- `.foundation-term.tooltip-active` - Mobile active state

### Accessibility

- `aria-label` includes the definition for screen readers
- `tabindex="0"` ensures keyboard navigation
- Tooltips appear on `:focus` for keyboard users
- High contrast dark tooltip on light background

## Maintenance

### Consistency Checking

To find links without definitions:

```bash
# Extract all foundation links from chapters
grep -rh '\[\[#[a-z-]*\]\[' book/chapters --include="*.org" | \
  grep -o '#[a-z-]*' | sort -u > /tmp/used_ids.txt

# Compare with defined terms
grep '(".*"' book/glossary-data.el | sed 's/["()]//g' | \
  awk '{print $1}' | sort > /tmp/defined_ids.txt

# Show missing definitions
comm -23 /tmp/used_ids.txt /tmp/defined_ids.txt
```

### Performance

- **Export time**: <5% slower (filter is lightweight)
- **HTML size**: +15KB (~5% increase from 319KB to 334KB)
- **Runtime**: No JavaScript overhead on desktop (pure CSS)

## Future Enhancements

Possible improvements:

1. **Auto-extract from glossary.org**
   - Automatically sync glossary-data.el with glossary.org
   - Eliminates manual maintenance

2. **Multi-language support**
   - Norwegian definitions: `glossary-definitions-no`
   - Language switcher in HTML

3. **Interactive glossary page**
   - Auto-generate searchable glossary
   - Show "used in chapters X, Y, Z" for each term

4. **PDF support** (if Org-mode linking is fixed)
   - Requires fixing fuzzy link resolution in LaTeX export
   - Then pdfcomment tooltips would work in Adobe Reader, Okular

5. **Analytics**
   - Track which tooltips students view most
   - Identify confusing concepts

## Why HTML-Only?

PDF tooltips aren't supported because:

1. **Org-mode limitation**: Foundation concept links don't export as hyperlinks in LaTeX - they become plain bold text
2. **Viewer support**: Even if we generated `\pdftooltip` commands, they only work in Adobe Reader and Okular, not Evince or many other PDF readers
3. **Pedagogical value**: HTML version is where students read online; PDF is for printing/offline reference

For PDF users, the foundation chapters themselves serve as the glossary.

## Questions?

Contact: Henrik Sigstad
