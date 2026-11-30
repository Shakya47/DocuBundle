# Project Structure

This document describes the refactored project structure for multi-documentation support.

## Directory Structure

```
DocuBundle/
├── config/
│   └── docs-config.json          # Configuration for all documentation sources
├── src/
│   ├── __init__.py
│   ├── core/                      # Core processing modules
│   │   ├── __init__.py
│   │   ├── config_loader.py      # Loads and manages documentation configurations
│   │   ├── image_handler.py      # Handles image URL processing
│   │   ├── markdown_processor.py  # Processes markdown/MDX content
│   │   ├── git_handler.py        # Handles git repository operations
│   │   ├── file_utils.py         # File utility functions
│   │   └── pdf_generator.py      # PDF generation utilities
│   ├── adapters/                  # Documentation source adapters
│   │   ├── __init__.py
│   │   ├── base_adapter.py       # Base adapter class
│   │   ├── nextjs_adapter.py     # Next.js specific adapter
│   │   ├── react_adapter.py      # React specific adapter
│   │   ├── angular_adapter.py    # Angular specific adapter
│   │   └── tanstack_adapter.py   # TanStack Query specific adapter
│   └── cli/                       # Command-line interface
│       ├── __init__.py
│       └── export_cli.py         # CLI for exporting documentation
├── export.py                      # Main entry point (new)
├── export-docs.py                 # Legacy entry point (Next.js only)
├── styles.css                     # PDF styling
├── requirements.txt               # Python dependencies
└── README.md                      # Project documentation
```

## Architecture

### Configuration System

Documentation sources are configured in `config/docs-config.json`. Each source includes:
- Repository URL and branch
- Documentation directory path
- Image handling settings
- Version detection patterns

### Adapter Pattern

The project uses an adapter pattern to support different documentation sources:

- **BaseAdapter**: Provides common functionality for all documentation sources
- **Specific Adapters**: Extend BaseAdapter for source-specific behavior (e.g., NextJSAdapter for image URL detection)

### Core Modules

- **config_loader.py**: Manages loading and accessing documentation configurations
- **image_handler.py**: Handles image URL processing and detection
- **markdown_processor.py**: Processes markdown/MDX with frontmatter support
- **git_handler.py**: Handles git repository cloning with sparse checkout
- **file_utils.py**: File system utilities
- **pdf_generator.py**: PDF generation with wkhtmltopdf

### CLI Interface

The CLI supports:
- Interactive mode: Select documentation source from a menu
- Command-line mode: Direct export with `python export.py <doc_key>`
- HTML export option: `--save-html` (also accepts `--html`) to export HTML
- Markdown export option: `--save-md` to export combined Markdown
- Agent mode: `--no-interactive` and `--json` for machine-readable results
- MCP server: `python -m src.mcp_server` exposes source listing and export tools

## Adding New Documentation Sources

1. Add configuration to `config/docs-config.json`
2. (Optional) Create a custom adapter in `src/adapters/` if special handling is needed
3. (Optional) Add adapter mapping in `src/cli/export_cli.py`

The base adapter will work for most documentation sources without modification.

