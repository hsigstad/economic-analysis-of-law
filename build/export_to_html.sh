#!/bin/bash
# Export org-mode book to HTML format
# Usage: ./export_to_html.sh [full]
#
# Arguments:
#   full - Export full the book (default)
#
# This script:
# 1. Exports the org file to HTML using Emacs batch mode
# 2. Adds tooltips and mobile back button
# 3. Publishes to GitHub Pages and Dropbox

set -e  # Exit on error

# Configuration based on argument
BOOK_VERSION="${1:-full}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "$BOOK_VERSION" in
    full)
        INPUT_FILE="../book/book-html.org"
        OUTPUT_NAME="book"
        GITHUB_OUTPUT="book.html"
        ;;
    *)
        echo "Usage: $0 [full]"
        echo "  full - Export full the book (default)"
        exit 1
        ;;
esac

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

printf "${BLUE}=== Org-mode to HTML Export ($BOOK_VERSION) ===${NC}\n"
echo "Input file: $INPUT_FILE"

# Check if input file exists
if [ ! -f "$INPUT_FILE" ]; then
    printf "${RED}Error: File '$INPUT_FILE' not found${NC}\n"
    exit 1
fi

# Get absolute path and extract directory/basename
INPUT_ABS="$(cd "$(dirname "$INPUT_FILE")" && pwd)/$(basename "$INPUT_FILE")"
INPUT_DIR="$(dirname "$INPUT_ABS")"
INPUT_BASE="$(basename "$INPUT_FILE" .org)"

echo "Working directory: $INPUT_DIR"
echo "Base name: $INPUT_BASE"
echo ""

# Step 1: Export org to HTML
printf "${BLUE}Exporting org-mode to HTML...${NC}\n"
cd "$INPUT_DIR"

# Assemble the served stylesheet from the shared toolkit base (lib/style.css)
# plus this course's optional widget CSS. lib/ is vendored from teach/book/.
if [ -f "lib/style.css" ]; then
    cat lib/style.css $( [ -f style-widget.css ] && echo style-widget.css ) > style.css
    printf "${GREEN}✓ Assembled style.css (shared base + course widget)${NC}\n"
fi

# Load export init and the vendored shared filters (in lib/).
# GLOSSARY_DATA + BOOK_CONFIG are per-course (term data; exam chapter-number map).
EXPORT_INIT="$SCRIPT_DIR/export-init.el"
TOOLTIP_FILTER="$INPUT_DIR/lib/tooltip-filter.el"
GLOSSARY_DATA="$INPUT_DIR/glossary-data.el"
ACTIVATION_FILTER="$INPUT_DIR/lib/activation-questions-filter.el"
EXAM_FILTER="$INPUT_DIR/lib/exam-questions-filter.el"
BOOK_CONFIG="$INPUT_DIR/book-config.el"

emacs --batch \
    --load="$EXPORT_INIT" \
    --load="$GLOSSARY_DATA" \
    --load="$TOOLTIP_FILTER" \
    --load="$ACTIVATION_FILTER" \
    --load="$EXAM_FILTER" \
    --load="$BOOK_CONFIG" \
    --visit="$INPUT_ABS" \
    --eval "(org-export-to-file 'exam-html (concat (file-name-sans-extension (buffer-file-name)) \".html\"))"

if [ $? -eq 0 ]; then
    printf "${GREEN}✓ HTML export successful${NC}\n"
else
    printf "${RED}✗ HTML export failed${NC}\n"
    exit 1
fi

# Check output file
HTML_FILE="${INPUT_BASE}.html"

if [ ! -f "$HTML_FILE" ]; then
    printf "${RED}✗ HTML file not found${NC}\n"
    exit 1
fi

# Step 2: Add Norwegian tooltips
printf "${BLUE}Adding term tooltips...${NC}\n"
TOOLTIP_SCRIPT="$SCRIPT_DIR/add_tooltips.py"
TERMS_GLOSSARY="$SCRIPT_DIR/terms_glossary.json"   # per-course term data

if [ -f "$TOOLTIP_SCRIPT" ]; then
    python3 "$TOOLTIP_SCRIPT" "$HTML_FILE" "$HTML_FILE" "$TERMS_GLOSSARY" 2>&1 | grep -v "^Loading\|^Loaded\|^Processing\|^Found\|^Writing"
    if [ $? -eq 0 ]; then
        printf "${GREEN}✓ Term tooltips added${NC}\n"
    else
        printf "${YELLOW}⚠ Tooltip processing had issues (continuing anyway)${NC}\n"
    fi
else
    printf "${YELLOW}⚠ Tooltip script not found, skipping${NC}\n"
fi

# Step 3: Add mobile back button
printf "${BLUE}Adding mobile back button...${NC}\n"
BACK_BUTTON_SCRIPT="$SCRIPT_DIR/add_back_button.py"

if [ -f "$BACK_BUTTON_SCRIPT" ]; then
    python3 "$BACK_BUTTON_SCRIPT" "$HTML_FILE" "$HTML_FILE"
    if [ $? -eq 0 ]; then
        printf "${GREEN}✓ Mobile back button added${NC}\n"
    else
        printf "${YELLOW}⚠ Back button processing had issues (continuing anyway)${NC}\n"
    fi
else
    printf "${YELLOW}⚠ Back button script not found, skipping${NC}\n"
fi

# Get file info
HTML_SIZE=$(ls -lh "$HTML_FILE" | awk '{print $5}')

echo ""
printf "${GREEN}✓ HTML created successfully${NC}\n"
echo "  Location: $HTML_FILE"
echo "  Size: $HTML_SIZE"

# Write export summary
EXPORT_OUTPUT="export_${OUTPUT_NAME}_output.txt"
cat > "$EXPORT_OUTPUT" << EOF
HTML export ($BOOK_VERSION) completed successfully.

Source: $(basename "$INPUT_FILE")
Output: $HTML_FILE ($HTML_SIZE)
Date: $(date '+%Y-%m-%d %H:%M')

Export process:
1. Org-mode to HTML: SUCCESS
EOF

echo ""
printf "${GREEN}=== Export Complete ===${NC}\n"
echo "Summary written to: $EXPORT_OUTPUT"

# NOTE: This script only BUILDS the book (book-html.html). Publishing is handled
# separately by .github/workflows/pages.yml (CI), which assembles the full student
# site (build/build_site.py --assemble) and deploys it straight to GitHub Pages via
# actions/upload-pages-artifact — served at
# https://hsigstad.github.io/economic-analysis-of-law/.

# Print local access info
echo ""
printf "${BLUE}=== Local Access ===${NC}\n"
echo "To view locally, run:"
echo "  cd $INPUT_DIR && python3 -m http.server 8000"
echo ""
echo "Then open:"
echo "  http://localhost:8000/$HTML_FILE"
echo ""
echo "For mobile (same Wi-Fi), use your computer's IP:"
echo "  ip a | grep 'inet ' | grep -v '127.0.0.1'"
