# Contributing to DocuBundle

Thank you for your interest in contributing to DocuBundle! This document provides guidelines and instructions for contributing.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- A clear, descriptive title
- Steps to reproduce the issue
- Expected vs. actual behavior
- Your environment (OS, Python version, etc.)
- Any relevant error messages or logs

### Suggesting Features

Feature suggestions are welcome! Please open an issue with:
- A clear description of the feature
- Use cases and examples
- Any potential implementation ideas

### Adding New Documentation Sources

One of the easiest ways to contribute is by adding support for new documentation sources!

1. **Add Configuration**: Edit `config/docs-config.json` and add a new entry
2. **Test**: Run `python export.py <your-doc-key>` to test
3. **Create Adapter (if needed)**: If the documentation source needs special handling, create an adapter in `src/adapters/`
4. **Submit PR**: Open a pull request with your changes

See the [README](README.md#adding-new-documentation-sources) for detailed instructions.

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes**: Follow the coding style and add tests if applicable
4. **Test your changes**: Ensure everything works as expected
5. **Commit your changes**: Write clear, descriptive commit messages
6. **Push to your fork**: `git push origin feature/your-feature-name`
7. **Open a Pull Request**: Provide a clear description of your changes

## Development Setup

1. Clone your fork:
   ```bash
   git clone https://github.com/shakya47/docs-downloader.git
   cd docs-downloader
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install wkhtmltopdf (see [README](README.md#installation))

4. Test your changes:
   ```bash
   python export.py list
   python export.py nextjs --save-html --save-md
   ```

## Code Style

- Follow PEP 8 Python style guide
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and modular
- Add comments for complex logic

## Project Structure

- `src/core/` - Core processing modules
- `src/adapters/` - Documentation source adapters
- `src/cli/` - Command-line interface
- `config/` - Configuration files
- `export.py` - Main entry point

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for more details.

## Testing

Before submitting a PR, please:
- Test with at least one documentation source
- Verify PDF generation works
- Check that images are loaded correctly
- Ensure no errors occur

## Pull Request Process

1. Update the README if needed
2. Update CHANGELOG.md with your changes
3. Ensure your code follows the project's style
4. Test thoroughly
5. Submit the PR with a clear description

## Questions?

Feel free to open an issue for any questions or discussions!

