# Build Scripts

This directory contains scripts for exporting and compiling course materials from Org-mode format.

## Files in This Directory

- **export_to_html.sh** - Export org-mode to HTML and publish to GitHub Pages/Dropbox
- **export_to_pdf.sh** - Export org-mode to PDF via LaTeX
- **export-init.el** - Custom Emacs initialization for org-mode export (loaded by both scripts)
- **output/** - Build artifacts (not tracked in git)

## Overview

The course materials are written in Org-mode (`.org` files) and can be exported to multiple formats:
- **PDF** (via LaTeX) - primary format for the textbook
- **HTML** - for web viewing

Both export scripts automatically load `export-init.el` which configures Emacs for proper export (including optional features like `:ignore:` tag support).

## Available Scripts

### `export_to_pdf.sh`

Exports Org-mode files to PDF format via LaTeX compilation.

**Usage:**
```bash
# Export the default file (master.org)
cd build
./export_to_pdf.sh

# Export a specific file
./export_to_pdf.sh ../book/chapters/12_criminal_law.org
```

**What it does:**
1. Exports the `.org` file to LaTeX using Emacs batch mode
2. Compiles LaTeX to PDF using `pdflatex` (3 passes for cross-references)
3. Checks for errors and warnings
4. Reports output location, size, and page count
5. Creates a `compile_output.txt` summary file

**Requirements:**
- Emacs with Org-mode
- pdflatex (from a TeX distribution like TeX Live)
- pdfinfo (usually included with poppler-utils)

**Output:**
- `*.tex` - LaTeX source file
- `*.pdf` - Compiled PDF document
- `compile_output.txt` - Compilation summary
- Various LaTeX auxiliary files (`.aux`, `.log`, `.out`, etc.)

### `export_to_html.sh`

Exports Org-mode files to HTML format.

**Usage:**
```bash
# Export the default file (master.org)
cd build
./export_to_html.sh

# Export a specific file
./export_to_html.sh ../book/chapters/12_criminal_law.org
```

**What it does:**
1. Exports the `.org` file to HTML using Emacs batch mode
2. Reports output location and size
3. Creates an `export_html_output.txt` summary file

**Requirements:**
- Emacs with Org-mode

**Output:**
- `*.html` - HTML document
- `export_html_output.txt` - Export summary

## Quick Start

### First Time Setup

Ensure you have the required dependencies:

```bash
# Check if Emacs is installed
which emacs

# Check if pdflatex is installed
which pdflatex

# Check if pdfinfo is installed
which pdfinfo

# If missing, install on Debian/Ubuntu:
sudo apt-get install emacs texlive-full poppler-utils

# REQUIRED: Install org-contrib for :ignore: tag support
sudo apt-get install elpa-org-contrib
```

### Required: Install org-contrib

The repository uses `:ignore:` tags in org-mode files, which requires the `org-contrib` package.

**Install on Ubuntu/Debian:**
```bash
sudo apt-get install elpa-org-contrib
```

**Install on other systems:**
```bash
# In Emacs
M-x package-install RET org-contrib RET
```

**After installation**, verify it works by running an export. You should see:
```
✓ ox-extra loaded: :ignore: tag support enabled
```

If you see a warning about ox-extra not being available, the package isn't installed correctly.

### Compile the Book

```bash
cd /home/henrik/economic-analysis-of-law/build
./export_to_pdf.sh
```

The compiled PDF will be at: `/home/henrik/economic-analysis-of-law/book/master.pdf`

### Export Individual Chapters

To compile a single chapter:

```bash
cd /home/henrik/economic-analysis-of-law/build
./export_to_pdf.sh ../book/foundations/05_welfare_efficiency_cba.org
```

## Troubleshooting

### Common Issues

**"File not found" error:**
- Check that the input file path is correct
- Use relative or absolute paths

**pdflatex errors:**
- Check the `.log` file in the same directory as the source file
- Look for lines starting with `!` for error messages
- Common issues: missing packages, syntax errors in LaTeX

**Emacs export fails:**
- Verify Emacs can find org-mode: `emacs --batch --eval "(require 'org)"`
- Check that the `.org` file has valid syntax

**Cross-reference warnings:**
- The script runs pdflatex 3 times to resolve all references
- If warnings persist, they may be cosmetic (bookmark levels, overfull boxes)

### Viewing the Log

For detailed compilation information:

```bash
cd /home/henrik/economic-analysis-of-law/book
cat compile_output.txt       # Quick summary
less master.log              # Full LaTeX log
```

## Output Directory

By default, all output files are created in the same directory as the source `.org` file.

For the main book:
- Source: `/home/henrik/economic-analysis-of-law/book/master.org`
- Output: `/home/henrik/economic-analysis-of-law/book/master.pdf`
- Logs: `/home/henrik/economic-analysis-of-law/book/compile_output.txt`

## Development Notes

### Script Architecture

Both scripts follow a similar pattern:
1. Validate input file
2. Set up paths and configuration
3. Run export/compilation with error checking
4. Report results with color-coded output
5. Create summary file

### Exit Codes

- `0` - Success
- `1` - Error (file not found, compilation failed, etc.)

### Customization

You can modify the default file location in each script:
```bash
DEFAULT_FILE="../book/master.org"
```

## Integration with Workflow

These scripts are designed to integrate with the course development workflow:

1. Edit `.org` files in `book/` directory
2. Run `export_to_pdf.sh` to compile
3. Check `compile_output.txt` for results
4. Review the generated PDF
5. Commit changes when ready

## See Also

- `/home/henrik/economic-analysis-of-law/workflow/` - Editing and quality-control processes
- `/home/henrik/economic-analysis-of-law/book/preamble.tex` - LaTeX preamble configuration
- Org-mode LaTeX export documentation: https://orgmode.org/manual/LaTeX-Export.html
