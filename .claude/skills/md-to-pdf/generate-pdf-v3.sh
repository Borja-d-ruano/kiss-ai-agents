#!/bin/bash

# PDF generation with mermaid diagram support
# Version 3: Works without framed.sty LaTeX package
# 
# Requirements:
#   - pandoc
#   - mmdc (mermaid-cli): npm install -g @mermaid-js/mermaid-cli
#   - xelatex (texlive)
#
# Usage: ./generate-pdf-v3.sh <input.md|input.mmd> [output.pdf]
# Date: 2025-12-16

set -e

INPUT_FILE="$1"

if [ -z "$INPUT_FILE" ]; then
    echo "Usage: $0 <input.md|input.mmd> [output.pdf]"
    exit 1
fi

# Absolute path of a file that may not exist yet (portable: macOS realpath has no -m)
abspath() {
    python3 -c 'import os, sys; print(os.path.abspath(sys.argv[1]))' "$1"
}

# Convert to absolute paths
INPUT_FILE=$(abspath "$INPUT_FILE")
if [ -n "$2" ]; then
    OUTPUT_FILE=$(abspath "$2")
else
    OUTPUT_FILE="${INPUT_FILE%.*}.pdf"
fi

if [ ! -f "$INPUT_FILE" ]; then
    echo "Error: Input file '$INPUT_FILE' not found"
    exit 1
fi

# Title: first level-1 heading, or the file name
DOC_TITLE=$(grep -m1 '^# ' "$INPUT_FILE" 2>/dev/null | sed 's/^# //' || true)
DOC_TITLE="${DOC_TITLE:-$(basename "${INPUT_FILE%.*}")}"

echo "📄 Generating PDF from: $INPUT_FILE"
echo "📁 Output: $OUTPUT_FILE"

# Create temporary directory for processing
TEMP_DIR=$(mktemp -d)
trap "rm -rf $TEMP_DIR" EXIT

# Copy input file
cp "$INPUT_FILE" "$TEMP_DIR/content.md"
cd "$TEMP_DIR"

# Count mermaid blocks
# grep -c already prints 0 when nothing matches (and exits 1): `|| echo 0` would print it twice
NUM_DIAGRAMS=$(grep -c '```mermaid' content.md 2>/dev/null || true)
NUM_DIAGRAMS=${NUM_DIAGRAMS:-0}
echo "📊 Found $NUM_DIAGRAMS mermaid diagrams"

if [ "$NUM_DIAGRAMS" -gt 0 ]; then
    # Extract mermaid blocks and convert to images
    echo "🔄 Extracting and converting mermaid diagrams..."
    
    # Use Python to properly extract and replace mermaid blocks
    python3 << 'PYTHON'
import re
import subprocess
import sys

with open('content.md', 'r') as f:
    content = f.read()

# Find all mermaid blocks
mermaid_pattern = re.compile(r'```mermaid\n(.*?)```', re.DOTALL)
matches = list(mermaid_pattern.finditer(content))

print(f"  Found {len(matches)} mermaid blocks to convert")

for i, match in enumerate(matches, 1):
    mermaid_content = match.group(1)
    mmd_file = f'diagram_{i}.mmd'
    png_file = f'diagram_{i}.png'
    
    # Save mermaid content
    with open(mmd_file, 'w') as f:
        f.write(mermaid_content)
    
    # Convert to PNG
    print(f"  Converting diagram {i}...")
    result = subprocess.run(
        ['mmdc', '-i', mmd_file, '-o', png_file, '-t', 'default', '-b', 'white', '-w', '1200'],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"  Warning: Failed to convert {mmd_file}: {result.stderr}", file=sys.stderr)

# Replace mermaid blocks with image references
counter = [1]
def replacer(match):
    img = f'\n![Diagram {counter[0]}](diagram_{counter[0]}.png)\n'
    counter[0] += 1
    return img

result = mermaid_pattern.sub(replacer, content)

with open('final_content.md', 'w') as f:
    f.write(result)

print(f"  ✅ All {len(matches)} diagrams processed")
PYTHON

else
    cp content.md final_content.md
fi

# Generate PDF with pandoc
echo "📝 Generating PDF with pandoc..."

# Create LaTeX header for code block formatting
LATEX_HEADER=$(cat << 'EOF'
\usepackage{xcolor}
\usepackage{fancyvrb}
\usepackage{framed}
\usepackage{fontspec}

% Set JetBrains Mono as monospace font
% fontspec will automatically find it from system fonts
\setmonofont{JetBrains Mono}[
    Scale=0.9,
    UprightFont=* Regular,
    BoldFont=* Bold,
    ItalicFont=* Italic,
    BoldItalicFont=* Bold Italic
]

% Fallback to DejaVu Sans Mono if JetBrains Mono not available
\IfFontExistsTF{JetBrains Mono}{}{%
    \setmonofont{DejaVu Sans Mono}[Scale=0.9]
}

% Code block colors (GitHub-inspired)
\definecolor{codebg}{RGB}{246,248,250}
\definecolor{codeborder}{RGB}{208,215,222}

% Redefine Verbatim environment for better code block formatting
\DefineVerbatimEnvironment{Highlighting}{Verbatim}{
    commandchars=\\\{\},
    frame=single,
    framerule=1pt,
    rulecolor=\color{codeborder},
    framesep=10pt,
    fontsize=\footnotesize,
    formatcom=\color{black}\ttfamily
}

% Add background color to code blocks using framed package
\renewenvironment{Shaded}{%
    \def\FrameCommand{%
        {\color{codeborder}\vrule width 1pt}%
        \hspace{10pt}%
        \colorbox{codebg}%
    }%
    \MakeFramed{\advance\hsize-\width\FrameRestore}%
    \vspace{5pt}%
}{%
    \vspace{5pt}%
    \endMakeFramed%
}

% Inline code styling with background and JetBrains Mono
\let\oldtexttt\texttt
\renewcommand{\texttt}[1]{%
    \colorbox{codebg}{%
        {\ttfamily\footnotesize\color{black}#1}%
    }%
}
EOF
)

# Save header to file
echo "$LATEX_HEADER" > latex_header.tex

pandoc final_content.md \
    --from markdown \
    --to pdf \
    --output "$OUTPUT_FILE" \
    --pdf-engine=xelatex \
    --table-of-contents \
    --toc-depth=3 \
    --variable geometry:margin=2cm \
    --variable fontsize=11pt \
    --variable urlcolor=blue \
    --variable linkcolor=blue \
    -V colorlinks=true \
    --highlight-style=pygments \
    --include-in-header=latex_header.tex \
    --metadata title="$DOC_TITLE" \
    --metadata date="$(date '+%Y-%m-%d')" \
    2>&1 | grep -v "^\\[WARNING\\]" || true

# Verify output
if [ -f "$OUTPUT_FILE" ]; then
    SIZE=$(ls -lh "$OUTPUT_FILE" | awk '{print $5}')
    echo "✅ PDF generated successfully: $OUTPUT_FILE ($SIZE)"
else
    echo "❌ Error: PDF generation failed"
    exit 1
fi
