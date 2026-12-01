---
name: md-to-pdf
description: Convert Markdown (.md) or Mermaid Markdown (.mmd) files to PDF with diagram support, table of contents, and professional styling. Use when the user asks to convert, export or generate a PDF from a .md/.mmd file, a plan, documentation or a report ("generar PDF", "exportar a PDF", "convertir a PDF").
---
<!-- harness:managed:start -->
<!-- harness:managed:meta source=harness/skills/md-to-pdf/SKILL.md sha256=24f05e98a1993754 -->
<!-- NO EDITAR A MANO. Generado desde harness/skills/md-to-pdf/SKILL.md por scripts/harness-sync.py -->
# Markdown/Mermaid to PDF Converter

This skill converts Markdown and Mermaid Markdown files to professionally styled PDF documents with automatic diagram rendering, syntax highlighting, and table of contents.

## When to Use

- User asks to convert a `.md` file to PDF
- User asks to export a plan, documentation, or report to PDF
- User wants to generate a PDF from a markdown document with mermaid diagrams
- User mentions "generar PDF", "exportar a PDF", or "convertir a PDF"

## The Script

The PDF generator lives **in this skill's folder**, next to this `SKILL.md`:

```
generate-pdf-v3.sh
```

In a project it is reachable at the canonical copy `harness/skills/md-to-pdf/generate-pdf-v3.sh`, or at the generated one for your tool (e.g. `.claude/skills/md-to-pdf/generate-pdf-v3.sh`). It takes `.md` and `.mmd` alike: every ```` ```mermaid ```` block is rendered to PNG before pandoc runs.

## Usage

```bash
bash <skill-folder>/generate-pdf-v3.sh INPUT_FILE.md [output.pdf]
```

### Examples

```bash
# Convert with auto-named output (same name as input, .pdf)
bash .claude/skills/md-to-pdf/generate-pdf-v3.sh .pacto/plans/current/<slug>/design.md

# Convert with custom output name
bash .claude/skills/md-to-pdf/generate-pdf-v3.sh docs/PLAN_EJEMPLO.mmd docs/mi-documento.pdf
```

To run from anywhere in the repo:

```bash
bash "$(git rev-parse --show-toplevel)/.claude/skills/md-to-pdf/generate-pdf-v3.sh" \
  /path/to/input.md \
  /path/to/output.pdf
```

## Requirements

The script requires these tools to be installed:

| Tool | Purpose | Install Command |
|------|---------|-----------------|
| `pandoc` | Markdown to PDF conversion | `sudo dnf install pandoc` |
| `xelatex` | PDF engine with font support | `sudo dnf install texlive-xetex` |
| `mmdc` | Mermaid diagram rendering | `npm install -g @mermaid-js/mermaid-cli` |
| Puppeteer Chrome | Required by mmdc | `npx puppeteer browsers install chrome-headless-shell` |
| `framed.sty` | LaTeX code block styling | `sudo dnf install texlive-framed` |
| `xcolor.sty` | LaTeX colors | `sudo dnf install texlive-xcolor` |
| `fancyvrb.sty` | LaTeX verbatim | `sudo dnf install texlive-fancyvrb` |
| `fontspec.sty` | LaTeX font support | `sudo dnf install texlive-fontspec` |
| JetBrains Mono | Monospace font for code | Install from jetbrains.com/mono |

### Quick Install (Fedora)

```bash
# System packages
sudo dnf install -y pandoc texlive-xetex texlive-framed texlive-xcolor texlive-fancyvrb texlive-fontspec

# Node packages
npm install -g @mermaid-js/mermaid-cli
npx puppeteer browsers install chrome-headless-shell
```

### Quick Install (macOS)

```bash
brew install pandoc
brew install --cask mactex-no-gui        # xelatex + the LaTeX packages above
npm install -g @mermaid-js/mermaid-cli
npx puppeteer browsers install chrome-headless-shell
```

## Features

The script provides:

1. **Mermaid Diagram Support**: Converts `mermaid` code blocks to PNG images
2. **Table of Contents**: Auto-generated TOC with 3 levels of depth
3. **Syntax Highlighting**: Code blocks with Pygments styling
4. **Professional Styling**:
   - JetBrains Mono font for code
   - GitHub-inspired code block colors
   - Proper margins and spacing
5. **Metadata**: Title from the document's first `# ` heading (or the file name), and today's date

## Troubleshooting

### "<package>.sty not found"

```bash
sudo dnf install texlive-<package>
# or on Ubuntu:
sudo apt install texlive-latex-extra
```

### "Could not find Chrome" (mermaid)

```bash
npx puppeteer browsers install chrome-headless-shell
```

### Mermaid diagrams not rendering

The script will still generate a PDF even if mermaid fails - diagrams will just be missing. Check:
1. Chrome is installed for puppeteer
2. The mermaid syntax is valid

### Font warnings

If JetBrains Mono is not installed, the script falls back to DejaVu Sans Mono automatically.

## Output

- Success message with file size: `✅ PDF generated successfully: output.pdf (246K)`
- Error message if failed: `❌ Error: PDF generation failed`
<!-- harness:managed:end -->
