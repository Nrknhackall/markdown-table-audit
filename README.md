# Markdown Table Audit

Check Markdown pipe tables for header, separator, and body rows with inconsistent column counts. Escaped pipes and pipes inside inline code are treated as cell content. Fenced code examples are skipped; the source document is not modified.

```powershell
python markdown_table_audit.py README.md
```

Requires Python 3.10+ and the standard library only. Exit status is 0 when table widths match, 1 when issues are found or no valid pipe table exists, and 2 when the file cannot be read.

Run tests with `python -m unittest discover -s tests -v`.
