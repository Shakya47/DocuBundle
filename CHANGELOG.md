# Changelog

Notable changes to DocuBundle are recorded here. Entries are grouped by release; unreleased work stays under `Unreleased`.

## Unreleased

### Added

- JSON and non-interactive CLI modes for automation.
- Optional MCP stdio server for AI-agent clients.
- Markdown export with source-relative links rewritten when their targets exist in the clone.
- HTML and Markdown output flags, with `--no-pdf` for exports that do not need PDF generation.

### Changed

- Rebranded the project as DocuBundle and updated its package and console command.
- Replaced the previous license with MIT.
- Refreshed project documentation and removed obsolete release-preparation and migration notes.

## 1.0.0 — 2025-12-21

Initial multi-source exporter release, including PDF generation through `pdfkit`/`wkhtmltopdf`, documentation adapters, and configurable source definitions.
