# DocuBundle Agent Guide

DocuBundle exports documentation configured in `config/docs-config.json` to PDF, HTML, and Markdown. Use its CLI or MCP tools instead of scraping the source repositories separately.

## CLI

After installing the project (`python -m pip install -e .`), use `docubundle`; alternatively, from the repository root run `python export.py`.

```bash
# Get source keys and display names
docubundle list --json --no-interactive

# Export Markdown without requiring wkhtmltopdf
docubundle nextjs --save-md --no-pdf --json --no-interactive

# Export Markdown and HTML; still generate PDF unless --no-pdf is specified
docubundle nextjs --save-md --save-html --no-pdf --json --no-interactive
```

In JSON mode, standard output contains one JSON object. Progress and diagnostics go to standard error. A successful export has `ok: true` and a `files` object with absolute output paths. A failed export has `ok: false` and an `error` message. Exit code `0` indicates success, `1` an export failure, and `2` an invalid source or CLI usage.

## MCP

Install MCP support with Python 3.10 or later using `python -m pip install -e ".[mcp]"`, then launch `python -m src.mcp_server` from the repository root using an MCP-compatible client's stdio transport.

- `list_sources` returns configured source keys and display names.
- `export_documentation` accepts `doc_key`, `save_html`, `save_md`, and `save_pdf`, and returns status plus output paths.

`save_pdf` defaults to `true`. Set it to `false` when only HTML or Markdown is needed.

## Operational Notes

- Exporting clones or updates a remote Git repository and reads its documentation files. Only invoke exports for configured sources you trust.
- An export may need network access. PDF generation additionally requires `wkhtmltopdf`; use `save_pdf: false` or `--no-pdf` for Markdown/HTML-only jobs.
- Combined Markdown output rewrites relative links to files present in the cloned source into GitHub links. Links that cannot be resolved locally are left unchanged.
- Run `python -m unittest discover -v` to execute the project tests.
