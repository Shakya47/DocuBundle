# Changelog

Notable changes to DocuBundle are recorded here. Entries are grouped by release; unreleased work stays under `Unreleased`.

## Unreleased

### Added

- JSON and non-interactive CLI modes for automation.
- Optional MCP stdio server for AI-agent clients.
- Markdown export with source-relative links rewritten when their targets exist in the clone.
- Public website-path crawling with same-origin link discovery and nested-path contents.
- Explicit `--save-md`, `--save-html`, and `--save-pdf` format flags; Markdown is the default.

### Changed

- Rebranded the project as DocuBundle and updated its package and console command.
- Replaced the previous license with MIT.
- Refreshed project documentation and removed obsolete release-preparation and migration notes.

## 1.0.0 — 2025-12-21

Initial multi-source exporter release, including PDF generation through `pdfkit`/`wkhtmltopdf`, documentation adapters, and configurable source definitions.
