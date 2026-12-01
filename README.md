# DocuBundle

**Turn developer documentation into portable PDF, HTML, and Markdown exports.**

[![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f.svg)](LICENSE)
[![Python 3.7+](https://img.shields.io/badge/python-3.7%2B-3776ab.svg)](https://www.python.org/)
[![Issues](https://img.shields.io/github/issues/Shakya47/DocuBundle)](https://github.com/Shakya47/DocuBundle/issues)

DocuBundle is an open-source project maintained by [Shakya47](https://github.com/Shakya47). It is an independently maintained continuation of a previously published documentation exporter; its original upstream repository is no longer available.

## Get started

### Requirements

- Python 3.7 or later
- Git
- `wkhtmltopdf` for PDF output only

### Install

```bash
git clone https://github.com/Shakya47/DocuBundle.git
cd DocuBundle
python -m pip install -e .
```

### Export

#### Examples

```bash
# See configured sources
docubundle list

# Create the default Markdown export
docubundle nextjs

# Save PDF explicitly
docubundle nextjs --save-pdf

# Save HTML and Markdown
docubundle nextjs --save-html --save-md

# Crawl a public documentation section and its nested pages
docubundle crawl https://posthog.com/handbook
```

When no format flag is provided, DocuBundle saves Markdown. Choose any combination of `--save-md`, `--save-html`, and `--save-pdf` to select output formats. Run `docubundle --help` for all options. You can also use `python export.py` from the repository root.

`crawl` follows same-origin links under the requested path, observes the site's `robots.txt`, identifies itself as DocuBundle, and waits between requests. It stops on CAPTCHA/verification pages or access/rate-limit responses; it does not disguise traffic or bypass challenges. Crawls are limited to 200 pages by default (up to 1,000 with `--max-pages`). Each page becomes a Markdown section, with nested URL paths reflected in the generated table of contents.

## AI-agent interfaces

The CLI supports non-interactive execution and JSON output:

```bash
docubundle list --json --no-interactive
docubundle nextjs --json --no-interactive
```

JSON goes to standard output; progress and diagnostics go to standard error. Export commands return non-zero exit codes on failure.

For MCP-compatible clients, install the optional integration with Python 3.10 or later:

```bash
python -m pip install -e ".[mcp]"
python -m src.mcp_server
```

The stdio server exposes `list_sources`, `export_documentation`, and `crawl_documentation`. The crawl tool follows the same URL scope, robots.txt, request pacing, and verification-stop behavior as the CLI. See [AGENTS.md](AGENTS.md) for the machine-readable result shape and operating notes.

## Supported sources

Source keys and settings are maintained in [`config/docs-config.json`](config/docs-config.json).

| Key | Documentation |
| --- | --- |
| `nextjs` | Next.js |
| `react` | React |
| `angular` | Angular |
| `tanstack` | TanStack Query |
| `tanstack-query` | TanStack Query |
| `tanstack-router` | TanStack Router |
| `v8` | V8 |
| `vite` | Vite |
| `webpack` | Webpack |
| `nx` | Nx |
| `yjs` | Yjs |
| `xstate` | XState |
| `ai-ui-sdk` | AI UI SDK |

## Output notes

- Markdown is the default export format. PDF generation is opt-in with `--save-pdf` and requires `wkhtmltopdf`.
- `--save-html` writes a rendered HTML file. `--save-md` combines the source Markdown/MDX files into one file.
- Relative Markdown links to files present in the cloned source are rewritten to GitHub links so they remain usable after the files are combined. Unresolved links are left unchanged.
- Exports clone or update repositories and may access remote images. Only use configured sources you trust.

## Development

```bash
python -m unittest discover -v
python export.py list --json --no-interactive
```

The static GitHub Pages site is in [`web/`](web/). It uses plain HTML and CSS with no frontend build dependencies. See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for an overview and [CONTRIBUTING.md](CONTRIBUTING.md) to contribute.

## Project

- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [Changelog](CHANGELOG.md)
- [MIT License](LICENSE)
