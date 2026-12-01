# Architecture

DocuBundle separates source configuration, repository-specific behavior, and the export interfaces.

## Repository map

```text
config/docs-config.json   Source repositories and processing settings
src/adapters/             Base adapter and source-specific adapters
src/core/                 Cloning, file handling, Markdown, images, and PDF
src/cli/                  Interactive and automation-friendly CLI
src/mcp_server.py         Optional MCP stdio server
tests/                    Focused Python tests
web/                      Static GitHub Pages project site (HTML/CSS)
export.py                 CLI entry point
styles.css                PDF styling
```

## Export flow

1. [`DocConfig`](src/core/config_loader.py) loads source definitions.
2. An adapter clones or updates the configured repository and identifies documentation files.
3. Core processors handle Markdown/MDX, frontmatter, and image references.
4. The CLI writes Markdown by default and generates HTML/PDF only when their save flags are selected.
5. The MCP server exposes source listing and export through the same CLI service.

Most sources work with [`BaseAdapter`](src/adapters/base_adapter.py). Add a specialized adapter only when a source requires behavior the base adapter cannot provide. For setup and checks, see [CONTRIBUTING.md](CONTRIBUTING.md).
