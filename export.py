#!/usr/bin/env python3
"""
Main entry point for documentation exporter
Supports multiple documentation sources: Next.js, React, Angular, TanStack, etc.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.cli.export_cli import main

if __name__ == "__main__":
    raise SystemExit(main())

