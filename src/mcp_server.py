"""MCP stdio server exposing DocuBundle documentation export tools."""
import sys
import threading
from contextlib import redirect_stdout
from typing import Any, Dict

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as error:
    raise SystemExit(
        "MCP support is optional. Install it with: "
        'python -m pip install -e ".[mcp]"'
    ) from error

from src.cli.export_cli import ExportCLI


server = FastMCP("DocuBundle")
_export_lock = threading.Lock()


@server.tool()
def list_sources() -> Dict[str, Any]:
    """List configured documentation sources."""
    cli = ExportCLI()
    sources = [
        {"key": key, "name": cli.config_loader.get_doc_name(key)}
        for key in cli.config_loader.list_available_docs()
    ]
    return {"ok": True, "sources": sources}


@server.tool()
def export_documentation(
    doc_key: str,
    save_html: bool = False,
    save_md: bool = False,
    save_pdf: bool = True,
) -> Dict[str, Any]:
    """Export a source and return status, errors, and generated file paths."""
    cli = ExportCLI()
    with _export_lock:
        with redirect_stdout(sys.stderr):
            result = cli.export_documentation(
                doc_key.lower(),
                export_html=save_html,
                save_md=save_md,
                save_pdf=save_pdf,
            )
    return result


if __name__ == "__main__":
    server.run(transport="stdio")
