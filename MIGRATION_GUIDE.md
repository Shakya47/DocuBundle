# Migration Guide

## What Changed

DocuBundle has been refactored from a single-purpose Next.js documentation exporter to a multi-source, extensible documentation exporter.

## Key Changes

### 1. New Entry Point
- **Old**: `python export-docs.py` (Next.js only)
- **New**: `python export.py` (supports multiple sources)

### 2. Modular Architecture
The code has been split into:
- **Core modules** (`src/core/`): Reusable processing logic
- **Adapters** (`src/adapters/`): Documentation source-specific handlers
- **CLI** (`src/cli/`): User interface

### 3. Configuration-Based
Documentation sources are now configured in `config/docs-config.json` instead of hardcoded values.

## Usage Comparison

### Before (Next.js only)
```bash
python export-docs.py
```

### After (Multi-source)
```bash
# Interactive mode
python export.py

# Direct export
python export.py nextjs
python export.py react
python export.py angular
python export.py tanstack

# List available sources
python export.py list
```

## Backward Compatibility

The original `export-docs.py` script is still available and works exactly as before for Next.js documentation. No breaking changes for existing users.

## Adding New Documentation Sources

### Simple Method (Configuration Only)
1. Add entry to `config/docs-config.json`
2. Run `python export.py <your-doc-key>`

### Advanced Method (Custom Adapter)
1. Add entry to `config/docs-config.json`
2. Create adapter in `src/adapters/your_adapter.py`
3. Add mapping in `src/cli/export_cli.py`
4. Run `python export.py <your-doc-key>`

## Benefits

1. **Extensibility**: Easy to add new documentation sources
2. **Maintainability**: Modular code structure
3. **Reusability**: Core logic shared across all sources
4. **Flexibility**: Source-specific behavior via adapters
5. **User Experience**: Interactive CLI for easy selection

