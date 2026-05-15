#!/usr/bin/env python3
"""
html_to_markdown.py
Convert all HTML files in a folder to Markdown.

Usage:
    # Convert each file individually
    python html_to_markdown.py <input_folder> [output_folder]

    # Merge all files into one combined Markdown file
    python html_to_markdown.py <input_folder> [output_folder] --merge
    python html_to_markdown.py <input_folder> [output_folder] --merge --merge-file combined.md

If output_folder is omitted, converted files are saved alongside the originals.

Requirements:
    pip install markdownify beautifulsoup4
"""

import argparse
import sys
from pathlib import Path

try:
    from markdownify import markdownify as md
    from bs4 import BeautifulSoup
except ImportError:
    print("Missing dependencies. Install them with:")
    print("  pip install markdownify beautifulsoup4")
    sys.exit(1)


def html_to_markdown(html: str) -> str:
    """Convert an HTML string to clean Markdown."""
    # Parse with BeautifulSoup to clean up the HTML first
    soup = BeautifulSoup(html, "html.parser")

    # Remove script and style tags (they don't belong in Markdown)
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    clean_html = str(soup)

    # Convert to Markdown
    result = md(
        clean_html,
        heading_style="ATX",        # Use # style headings
        bullets="-",                 # Use - for bullet lists
        strip=["img"],               # Strip img tags (optional; remove to keep them)
        newline_style="backslash",   # Preserve line breaks
    )

    # Clean up excessive blank lines
    lines = result.splitlines()
    cleaned_lines = []
    prev_blank = False
    for line in lines:
        is_blank = not line.strip()
        if is_blank and prev_blank:
            continue  # Skip consecutive blank lines
        cleaned_lines.append(line)
        prev_blank = is_blank

    return "\n".join(cleaned_lines).strip() + "\n"


def find_html_files(input_folder: Path) -> list[Path]:
    """Return all .html/.htm files sorted by relative path."""
    files = list(input_folder.rglob("*.html")) + list(input_folder.rglob("*.htm"))
    return sorted(files, key=lambda p: p.relative_to(input_folder))


def convert_folder(input_folder: Path, output_folder: Path) -> None:
    """Convert each HTML file to its own .md file."""
    html_files = find_html_files(input_folder)

    if not html_files:
        print(f"No HTML files found in '{input_folder}'.")
        return

    output_folder.mkdir(parents=True, exist_ok=True)
    success, failed = 0, 0

    for html_path in html_files:
        relative = html_path.relative_to(input_folder)
        out_path = output_folder / relative.with_suffix(".md")
        out_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            html_content = html_path.read_text(encoding="utf-8", errors="replace")
            markdown_content = html_to_markdown(html_content)
            out_path.write_text(markdown_content, encoding="utf-8")
            print(f"  ✓  {relative}  →  {out_path.relative_to(output_folder)}")
            success += 1
        except Exception as exc:
            print(f"  ✗  {relative}  —  ERROR: {exc}")
            failed += 1

    print(f"\nDone: {success} converted, {failed} failed.")


def merge_folder(input_folder: Path, output_folder: Path, merge_file: str) -> None:
    """Convert all HTML files and merge them into a single .md file."""
    html_files = find_html_files(input_folder)

    if not html_files:
        print(f"No HTML files found in '{input_folder}'.")
        return

    output_folder.mkdir(parents=True, exist_ok=True)
    out_path = output_folder / merge_file
    success, failed = 0, 0
    sections = []

    for html_path in html_files:
        relative = html_path.relative_to(input_folder)
        try:
            html_content = html_path.read_text(encoding="utf-8", errors="replace")
            markdown_content = html_to_markdown(html_content)

            # Add a top-level header and horizontal rule to separate each file
            header = f"# {relative}\n\n"
            separator = "\n\n---\n\n"
            sections.append(header + markdown_content + separator)

            print(f"  ✓  {relative}")
            success += 1
        except Exception as exc:
            print(f"  ✗  {relative}  —  ERROR: {exc}")
            failed += 1

    if sections:
        out_path.write_text("".join(sections).rstrip() + "\n", encoding="utf-8")
        print(f"\nMerged into: {out_path}")

    print(f"Done: {success} converted, {failed} failed.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert all HTML files in a folder to Markdown."
    )
    parser.add_argument(
        "input_folder",
        help="Folder containing HTML files (searched recursively).",
    )
    parser.add_argument(
        "output_folder",
        nargs="?",
        help="Destination folder for .md files (default: same as input).",
    )
    parser.add_argument(
        "--merge",
        action="store_true",
        help="Merge all converted files into a single Markdown file.",
    )
    parser.add_argument(
        "--merge-file",
        default="combined.md",
        metavar="FILENAME",
        help="Name of the merged output file (default: combined.md). Only used with --merge.",
    )
    args = parser.parse_args()

    input_folder = Path(args.input_folder).resolve()
    if not input_folder.is_dir():
        print(f"Error: '{input_folder}' is not a directory.")
        sys.exit(1)

    output_folder = (
        Path(args.output_folder).resolve()
        if args.output_folder
        else input_folder
    )

    print(f"Input  : {input_folder}")
    print(f"Output : {output_folder}")
    if args.merge:
        print(f"Mode   : merge  →  {args.merge_file}")
    else:
        print(f"Mode   : individual files")
    print()

    if args.merge:
        merge_folder(input_folder, output_folder, args.merge_file)
    else:
        convert_folder(input_folder, output_folder)


if __name__ == "__main__":
    main()
