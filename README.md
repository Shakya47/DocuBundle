# DocuBundle 📚

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

DocuBundle is an open-source project maintained by Shakya47. It independently continues an earlier documentation-exporter project whose original repository is no longer available. This repository is the home for its current development, releases, and community.

DocuBundle exports documentation from sources such as Next.js, React, Angular, TanStack, and V8 to PDF, HTML, and Markdown. It clones documentation repositories, processes Markdown/MDX files, and generates formatted output with images and a table of contents.

## ✨ Features

- **Multi-Source Support**: Export documentation from multiple sources including Next.js, React, Angular, TanStack Query, V8, and more
- **Accurate Content Replication**: Clones documentation from GitHub repositories and preserves layout and structure
- **Image Handling**: Fetches and embeds images from online documentation, ensuring all visual content is retained
- **Advanced Formatting**: Maintains integrity of code blocks, tables, and special markdown features
- **Custom PDF Styling**: Generates styled PDF documents with cover pages and detailed table of contents
- **Extensible Architecture**: Easy to add support for new documentation sources via configuration
- **Interactive CLI**: User-friendly command-line interface for easy document export
- **AI-Agent Support**: JSON CLI output and an optional Model Context Protocol (MCP) server

## Prerequisites

- Python 3.7+
- Git
- wkhtmltopdf

## Installation

### Step 1: Install wkhtmltopdf

**Windows:**

1. Download the Windows installer from [wkhtmltopdf downloads](https://wkhtmltopdf.org/downloads.html)
2. Run the installer and install to the default location (usually `C:\Program Files\wkhtmltopdf\`)
3. The script will automatically detect it if installed to the default location
4. **Optional:** If installed to a custom location, set the environment variable:
   ```powershell
   setx WKHTMLTOPDF_PATH "C:\Path\To\wkhtmltopdf\bin\wkhtmltopdf.exe"
   ```
   Then restart your terminal/PowerShell.

**Linux/macOS:**

- Follow the installation instructions on the [wkhtmltopdf downloads page](https://wkhtmltopdf.org/downloads.html)
- Ensure `wkhtmltopdf` is in your system PATH

### Step 2: Clone the Repository

```bash
git clone https://github.com/shakya47/docs-downloader.git
```

- Go into the Directory

```bash
cd docs-downloader
```

### Step 3: Install Python Dependencies

```bash
python -m pip install -e .
```

## Usage

### Interactive Mode

Run the script in interactive mode to select from available documentation sources:

```bash
python export.py
```

This will display a list of available documentation sources and prompt you to select one.

### Command Line Mode

Export a specific documentation source directly:

```bash
# Export Next.js documentation
python export.py nextjs

# Export React documentation
python export.py react

# Export Angular documentation
python export.py angular

# Export TanStack Query documentation
python export.py tanstack

# Export V8 Engine documentation
python export.py v8

# Export Vite documentation
python export.py vite

# Export Webpack documentation
python export.py webpack

# List all available documentation sources
python export.py list

# Export with HTML output as well
python export.py nextjs --save-html

# Export with HTML and Markdown output
python export.py nextjs --save-html --save-md

# Markdown only (skip PDF generation)
python export.py nextjs --save-md --no-pdf
```

The `--html` alias is also accepted for backwards compatibility.

### Using DocuBundle with AI Agents

The CLI is provider-neutral and suitable for agents that can run local commands. Use `--no-interactive` to prevent prompts and `--json` to write a machine-readable result to standard output. Progress and diagnostics are written to standard error, and failures return a non-zero exit code. See [AGENTS.md](AGENTS.md) for tool contracts and agent usage.

```bash
# Get source keys and display names as JSON
docubundle list --json

# Export without prompts and receive result JSON
docubundle nextjs --save-html --save-md --no-pdf --json --no-interactive
```

Install the optional MCP integration with Python 3.10 or later:

```bash
python -m pip install -e ".[mcp]"
python -m src.mcp_server
```

Configure an MCP-compatible client to start `python -m src.mcp_server` from the DocuBundle repository directory. The server exposes `list_sources` and `export_documentation` tools over MCP stdio. The export tool clones and reads the configured documentation source, so only run it for sources you trust.

### Legacy Script

The original `export-docs.py` script is still available for Next.js only:

```bash
python export-docs.py
```

## Supported Documentation Sources

- **Next.js** (`nextjs`) - Next.js framework documentation
- **React** (`react`) - React library documentation
- **Angular** (`angular`) - Angular framework documentation
- **TanStack Query** (`tanstack`) - TanStack Query documentation
- **V8 Engine** (`v8`) - V8 JavaScript engine documentation
- **Vite** (`vite`) - Vite build tool documentation
- **Webpack** (`webpack`) - Webpack bundler documentation
- **Rust-Wasm** (`rust-wasm`) - Rust and Web assembly

## Adding New Documentation Sources

To add support for a new documentation source, edit `config/docs-config.json` and add a new entry with the following structure:

```json
{
  "your-doc-key": {
    "name": "Your Documentation Name",
    "repo_url": "https://github.com/org/repo.git",
    "branch": "main",
    "docs_dir": "docs",
    "image_base_url": null,
    "image_path_args": "",
    "version_pattern": "v(\\d+\\.\\d+\\.\\d+)",
    "online_docs_url": "https://your-docs-url.com",
    "image_detection_url": null,
    "change_img_url": false,
    "use_default_url": false
  }
}
```

The tool will automatically use the base adapter for any new documentation source. For custom image handling or special processing, create a new adapter in `src/adapters/`.

## 📖 Examples

### Export Next.js Documentation

```bash
python export.py nextjs
```

This will:

1. Clone the Next.js documentation repository
2. Process all markdown/MDX files
3. Generate a PDF with cover page and table of contents
4. Output: `Next.js_Docs_v16.1_2025-12-21.pdf`

### Export with HTML Preview

```bash
python export.py v8 --html
```

This generates PDF and HTML files, allowing you to preview the content before PDF generation.

## 🐛 Troubleshooting

### wkhtmltopdf Not Found

If you get an error about wkhtmltopdf not being found:

1. **Windows**: Ensure it's installed in the default location or set the `WKHTMLTOPDF_PATH` environment variable
2. **Linux/macOS**: Ensure it's in your system PATH
3. Verify installation: `wkhtmltopdf --version`

### Network Errors (ContentNotFoundError)

If you encounter network errors when generating PDFs:

1. Check your internet connection
2. Verify image URLs are accessible
3. Try exporting HTML first: `python export.py <doc-key> --save-html`
4. Some images may need to be downloaded locally first

### Image URLs Not Working

For documentation sources with custom image handling:

- Check the `image_base_url` in `config/docs-config.json`
- Verify the image paths in the source documentation
- Create a custom adapter if needed (see `src/adapters/v8_adapter.py` for an example)

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

- 🐛 Found a bug? [Open an issue](https://github.com/shakya47/docs-downloader/issues)
- 💡 Have a feature idea? [Suggest it](https://github.com/shakya47/docs-downloader/issues)
- 📝 Want to add a new documentation source? Check out [CONTRIBUTING.md](CONTRIBUTING.md)

## 📄 License

DocuBundle is licensed under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Built with [pdfkit](https://github.com/JazzCore/python-pdfkit) and [wkhtmltopdf](https://wkhtmltopdf.org/)
- Inspired by the need for offline documentation access
- Thanks to all [contributors](https://github.com/shakya47/docs-downloader/graphs/contributors)

## 📚 Related Projects

- [Next.js Documentation](https://nextjs.org/docs)
- [React Documentation](https://react.dev)
- [Angular Documentation](https://angular.dev/overview)
- [TanStack Query Documentation](https://tanstack.com/query)
- [V8 Engine Documentation](https://v8.dev/docs)

---

Made with ❤️ for developers who love offline documentation
