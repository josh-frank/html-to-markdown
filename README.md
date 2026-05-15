# html-to-markdown

**Install dependencies**
```bash
pip install markdownify beautifulsoup4
```

**Run it**
```bash
# Save output alongside the originals
python html_to_markdown.py /path/to/html/folder

# Save output to a separate folder
python html_to_markdown.py /path/to/html/folder /path/to/output/folder

# Merge into the default "combined.md"
python html_to_markdown.py /path/to/html/folder --merge

# Merge into a custom filename
python html_to_markdown.py /path/to/html/folder /path/to/output --merge --merge-file all_docs.md
```

**What it does:**
- Recursively finds all `.html` / `.htm` files in the input folder
- Strips `<script>`, `<style>`, and `<noscript>` tags before converting
- Uses `#`-style ATX headings and `-` bullets
- Preserves subfolder structure in the output
- Cleans up excessive blank lines
- Reports a summary of successes and failures at the end