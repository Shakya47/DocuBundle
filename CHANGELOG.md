# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Renamed the project to DocuBundle and added AI-agent interfaces
- Added JSON output and non-interactive CLI options
- Added an optional MCP stdio server
- Rewrote relative links in combined Markdown exports to source repository URLs
- Support for Rust-Wasm documentation
- Support for V8 Engine documentation
- Support for Vite documentation
- Support for Webpack documentation
- Multi-documentation source support with adapter pattern
- Interactive CLI for selecting documentation sources
- Comprehensive error handling for network issues
- HTML export option for debugging

### Changed

- Reverted to using `pdfkit`/`wkhtmltopdf` for PDF generation (more reliable)
- Improved image URL handling for V8 documentation
- Enhanced error messages for better debugging

### Fixed

- Fixed duplicate `_img` path issue in V8 adapter
- Improved network error handling in PDF generation
- Fixed encoding errors when reading files with non-UTF-8 encoding (e.g., Vite docs)
- Added automatic encoding detection for markdown files

## [1.0.0] - 2025-12-21

### Changed

- Reverted to using `pdfkit`/`wkhtmltopdf` for PDF generation
  - More reliable and better quality PDF output
  - Requires manual installation of wkhtmltopdf binary
  - See README for installation instructions

### Dependencies

- Using: `pdfkit` (requires wkhtmltopdf binary)
- Updated: `bs4` → `beautifulsoup4` (proper package name)

### Added

- Support for V8 Engine documentation (`v8`)
- Multi-documentation source support with adapter pattern
- Interactive CLI for selecting documentation sources
