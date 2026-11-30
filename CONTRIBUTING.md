# Contributing

Thanks for helping improve DocuBundle. Bug reports, documentation fixes, new source adapters, and code contributions are welcome.

## Before opening an issue

Search existing issues, then include the command you ran, the documentation source key, expected behavior, actual behavior, and relevant environment details. Redact tokens and other private data from logs.

- [Report a bug](https://github.com/Shakya47/DocuBundle/issues/new?template=bug_report.md)
- [Request a feature](https://github.com/Shakya47/DocuBundle/issues/new?template=feature_request.md)
- [Report a security issue](SECURITY.md)

## Development setup

```bash
git clone https://github.com/Shakya47/DocuBundle.git
cd DocuBundle
python -m pip install -e .
```

Install `wkhtmltopdf` only if you need to test PDF generation. The optional MCP server can be installed with `python -m pip install -e ".[mcp]"` (Python 3.10+).

## Run checks

```bash
python -m unittest discover -v
python -m compileall -q src tests export.py
python export.py list --json --no-interactive
```

For changes to the web interface:

```bash
cd web
npm ci
npm run build
```

## Adding a documentation source

1. Add its repository, documentation directory, and display name to [`config/docs-config.json`](config/docs-config.json).
2. Use the existing `BaseAdapter` behavior where possible.
3. Add a dedicated adapter only when the source needs custom processing.
4. Add or update tests and document any source-specific requirements.

## Pull requests

- Keep changes focused and explain the user-visible behavior.
- Include tests for new behavior and update relevant documentation.
- Do not include generated exports, credentials, or downloaded documentation.
- Use the pull request template and link related issues.

For architecture and agent-specific workflows, see [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) and [AGENTS.md](AGENTS.md).
