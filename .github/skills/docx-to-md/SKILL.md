---
name: docx-to-md
description: 'Convert .docx files to high-quality .md files. Use when migrating documentation, turning reports into repo docs, preserving headings/lists/tables, and handling image/link conversion with validation checks.'
argument-hint: 'Provide source .docx path, destination .md path or folder, and preferred converter (pandoc|mammoth|python)'
user-invocable: true
---

# DOCX to Markdown Conversion

## Outcome
Produce a clean Markdown file from a DOCX source with preserved structure, readable formatting, and a short validation summary.

## When to Use
- Convert Word docs into repository documentation.
- Normalize externally authored reports into Markdown.
- Batch-convert DOCX files while preserving headings, lists, tables, links, and images.

## Inputs
- Source path: a single .docx file or a folder of .docx files.
- Destination path: output .md file path or output folder.
- Preferred conversion engine: pandoc, mammoth, or python fallback.
- Optional formatting policy: keep tables, wrap width, image directory.
- Default policy: use pandoc when available and do not add YAML frontmatter unless explicitly requested.

## Decision Logic
1. If `pandoc` is available, use it first for best structural fidelity.
2. If `pandoc` is unavailable but Node is available, use `mammoth` for simple clean output.
3. If neither is available, use a Python fallback (extract text and basic structure) and clearly report limitations.
4. If document contains many tables, footnotes, or complex references, prefer `pandoc` and run stricter validation.

## Procedure
1. Validate paths and create output directories when missing.
2. Detect available tools in this order: pandoc -> mammoth -> python fallback.
3. Convert the file(s):
   - Pandoc single-file example:
     - `pandoc input.docx -f docx -t gfm -o output.md --wrap=none`
   - Pandoc with extracted media:
     - `pandoc input.docx -f docx -t gfm -o output.md --extract-media=./media --wrap=none`
   - Mammoth example:
     - `npx mammoth input.docx output.md`
4. Post-process markdown for consistency:
   - Normalize heading spacing.
   - Fix list indentation.
   - Ensure fenced code blocks are closed.
   - Convert absolute local image paths to repo-relative paths where possible.
5. Run quality checks and produce a brief report.

## Quality Checks
- Output file exists and is non-empty.
- Heading count is within expected range versus source.
- No malformed Markdown link/image syntax.
- No obvious conversion artifacts (for example repeated blank lines > 2, orphan list markers, broken table separators).
- For media extraction mode, all referenced images exist.

## Completion Criteria
- Conversion completed with selected engine and exit status is successful.
- Markdown passes all quality checks or failures are listed with actionable fixes.
- Final response includes:
  - Converter used.
  - Output location.
  - Known limitations (if fallback path was used).

## Example Prompts
- Convert docs/specs/PRD.docx to docs/specs/PRD.md with pandoc and extract images.
- Batch-convert all .docx files in docs/incoming into docs/converted using best available tool.
- Convert report.docx to report.md and enforce GitHub-flavored Markdown output.

## Notes
- Prefer deterministic commands and report exact command lines used.
- If dependencies are missing, install only after confirming with the user.