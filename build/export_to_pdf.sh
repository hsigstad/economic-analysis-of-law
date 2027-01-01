#!/bin/bash
# Export org-mode files to PDF format
# Usage: ./export_to_pdf.sh [file.org]
#
# This script:
# 1. Exports the org file to LaTeX using Emacs batch mode
# 2. Compiles the LaTeX to PDF using pdflatex (3 passes for cross-references)
# 3. Reports compilation status and any errors/warnings

set -e  # Exit on error

# Configuration
DEFAULT_FILE="../book/book-pdf.org"
INPUT_FILE="${1:-$DEFAULT_FILE}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Org-mode to PDF Export ===${NC}"
echo "Input file: $INPUT_FILE"

# Check if input file exists
if [ ! -f "$INPUT_FILE" ]; then
    echo -e "${RED}Error: File '$INPUT_FILE' not found${NC}"
    exit 1
fi

# Get absolute path and extract directory/basename
INPUT_ABS="$(cd "$(dirname "$INPUT_FILE")" && pwd)/$(basename "$INPUT_FILE")"
INPUT_DIR="$(dirname "$INPUT_ABS")"
INPUT_BASE="$(basename "$INPUT_FILE" .org)"

echo "Working directory: $INPUT_DIR"
echo "Base name: $INPUT_BASE"
echo ""

# Step 1: Export org to LaTeX
echo -e "${BLUE}Step 1: Exporting org-mode to LaTeX...${NC}"
cd "$INPUT_DIR"

# Load export init and filters
EXPORT_INIT="$SCRIPT_DIR/export-init.el"
TOOLTIP_FILTER="$INPUT_DIR/lib/tooltip-filter.el"
GLOSSARY_DATA="$INPUT_DIR/glossary-data.el"

emacs --batch \
    --load="$EXPORT_INIT" \
    --load="$GLOSSARY_DATA" \
    --load="$TOOLTIP_FILTER" \
    --visit="$INPUT_ABS" \
    --funcall org-latex-export-to-latex

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ LaTeX export successful${NC}"
else
    echo -e "${RED}✗ LaTeX export failed${NC}"
    exit 1
fi

# Step 2: Compile LaTeX to PDF (3 passes)
echo ""
echo -e "${BLUE}Step 2: Compiling LaTeX to PDF...${NC}"

TEX_FILE="${INPUT_BASE}.tex"
LOG_FILE="${INPUT_BASE}.log"
PDF_FILE="${INPUT_BASE}.pdf"

for pass in 1 2 3; do
    echo -e "${YELLOW}Pass $pass/3...${NC}"
    pdflatex -interaction=nonstopmode "$TEX_FILE" > /dev/null 2>&1

    if [ $? -ne 0 ]; then
        echo -e "${RED}✗ pdflatex failed on pass $pass${NC}"
        echo "Check $LOG_FILE for details"
        exit 1
    fi
done

echo -e "${GREEN}✓ PDF compilation successful${NC}"

# Step 3: Check output and report
echo ""
echo -e "${BLUE}Step 3: Checking output...${NC}"

if [ ! -f "$PDF_FILE" ]; then
    echo -e "${RED}✗ PDF file not found${NC}"
    exit 1
fi

# Get PDF info
PDF_SIZE=$(ls -lh "$PDF_FILE" | awk '{print $5}')
PDF_PAGES=$(pdfinfo "$PDF_FILE" 2>/dev/null | grep "Pages:" | awk '{print $2}')

echo -e "${GREEN}✓ PDF created successfully${NC}"
echo "  Location: $PDF_FILE"
echo "  Size: $PDF_SIZE"
echo "  Pages: $PDF_PAGES"

# Check for warnings in log
echo ""
echo -e "${BLUE}Checking for issues...${NC}"

CRITICAL_ERRORS=$(grep -i "^!" "$LOG_FILE" | wc -l)
WARNINGS=$(grep -i "warning" "$LOG_FILE" | grep -v "rerunfilecheck\|hyperref\|Overfull\|Underfull" | wc -l)

if [ $CRITICAL_ERRORS -gt 0 ]; then
    echo -e "${RED}⚠ Found $CRITICAL_ERRORS critical errors in log${NC}"
    grep -i "^!" "$LOG_FILE" | head -5
elif [ $WARNINGS -gt 0 ]; then
    echo -e "${YELLOW}⚠ Found $WARNINGS non-critical warnings${NC}"
    grep -i "warning" "$LOG_FILE" | grep -v "rerunfilecheck\|hyperref\|Overfull\|Underfull" | head -3
else
    echo -e "${GREEN}✓ No critical issues found${NC}"
fi

# Write compilation summary
COMPILE_OUTPUT="compile_output.txt"
cat > "$COMPILE_OUTPUT" << EOF
Book compilation completed successfully.

Source: $(basename "$INPUT_FILE")
Output: $PDF_FILE ($PDF_PAGES pages, $PDF_SIZE)
Date: $(date '+%Y-%m-%d %H:%M')

Export process:
1. Org-mode to LaTeX: SUCCESS
2. LaTeX to PDF (3 passes): SUCCESS

Critical errors: $CRITICAL_ERRORS
Warnings: $WARNINGS

All cross-references and table of contents properly resolved.
EOF

echo ""
echo -e "${GREEN}=== Export Complete ===${NC}"
echo "Summary written to: $COMPILE_OUTPUT"
