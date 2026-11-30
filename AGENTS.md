# Agent guide

DocuBundle exports sources configured in [`config/docs-config.json`](config/docs-config.json). Prefer the CLI or MCP tools over implementing a separate downloader.

## CLI

Install from the repository root with `python -m pip install -e .`. If the `docubundle` command is not on `PATH`, run `python export.py` instead.

```bash
docubundle list --json --no-interactive
docubundle nextjs --save-md --no-pdf --json --no-interactive
docubundle nextjs --save-html --save-md --no-pdf --json --no-interactive
```

In JSON mode, standard output contains a single JSON object. Progress and diagnostics go to standard error. A successful export returns `ok: true` and a `files` object containing absolute paths. A failed export returns `ok: false` and an `error` message. Exit code `0` means success, `1` means export failure, and `2` means invalid CLI usage or an unknown source.

## MCP

Install the optional extra with Python 3.10 or later:

```bash
python -m pip install -e ".[mcp]"
python -m src.mcp_server
```

Run the server from the repository root with an MCP-compatible client's stdio transport.

- `list_sources` returns configured source keys and display names.
- `export_documentation` accepts `doc_key`, `save_html`, `save_md`, and `save_pdf`. `save_pdf` defaults to `true`; disable it for HTML/Markdown-only exports.

## Operational guidance

- Exporting clones or updates a configured remote Git repository and reads its files. Only invoke configured sources you trust.
- Network access may be required. PDF exports also require `wkhtmltopdf`.
- Combined Markdown exports rewrite relative links to files found in the clone. Links whose targets cannot be resolved locally are left unchanged.
- Run `python -m unittest discover -v` after code changes.
