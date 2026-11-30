"""CLI interface for exporting documentation"""
import sys
import argparse
import json
import traceback
from contextlib import redirect_stdout
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.core.config_loader import DocConfig
from src.core.pdf_generator import PDFGenerator
from src.core.file_utils import is_file_open
from src.adapters.nextjs_adapter import NextJSAdapter
from src.adapters.react_adapter import ReactAdapter
from src.adapters.angular_adapter import AngularAdapter
from src.adapters.tanstack_adapter import TanStackAdapter
from src.adapters.v8_adapter import V8Adapter


class ExportCLI:
    """Command-line interface for documentation export"""
    
    def __init__(self):
        self.config_loader = DocConfig()
        self.adapter_map = {
            'nextjs': NextJSAdapter,
            'react': ReactAdapter,
            'angular': AngularAdapter,
            'tanstack': TanStackAdapter,
            'v8': V8Adapter,
        }
    
    def list_available_docs(self):
        """List all available documentation sources"""
        docs = self.config_loader.list_available_docs()
        print("\nAvailable documentation sources:")
        print("-" * 50)
        for i, doc_key in enumerate(docs, 1):
            doc_name = self.config_loader.get_doc_name(doc_key)
            print(f"{i}. {doc_name} ({doc_key})")
        print("-" * 50)
        return docs
    
    def get_adapter(self, doc_key):
        """Get the appropriate adapter for a documentation source"""
        config = self.config_loader.get_config(doc_key)
        adapter_class = self.adapter_map.get(doc_key, None)
        
        if adapter_class is None:
            # Fallback to base adapter
            from src.adapters.base_adapter import BaseAdapter
            return BaseAdapter(config, doc_key)
        
        return adapter_class(config, doc_key)
    
    def export_documentation(self, doc_key, export_html=False, save_md=False, save_pdf=True):
        """Export documentation for a given source"""
        output_files = {}
        if not save_pdf and not (export_html or save_md):
            return {
                "ok": False,
                "doc_key": doc_key,
                "files": output_files,
                "error": "Select --save-html or --save-md when using --no-pdf.",
            }

        try:
            # Get adapter
            adapter = self.get_adapter(doc_key)
            
            # Clone repository
            adapter.clone_repository()

            html_all_content = None
            if export_html or save_pdf:
                adapter.initialize_image_handler()

                # Process files
                print("--------------------------------------------------------")
                print("Converting documentation to HTML...")
                html_all_content, _, _ = adapter.process_files()
                print("Converted all documentation to HTML.")

                if export_html:
                    output_html = f"{doc_key}_output.html"
                    with open(output_html, 'w', encoding='utf8') as f:
                        f.write(html_all_content)
                    output_files["html"] = str(Path(output_html).resolve())
                    print(f"HTML content exported to: {output_html}")

            # Export combined Markdown if requested
            if save_md:
                output_md = f"{doc_key}_output.md"
                markdown_content = adapter.get_markdown_content()
                with open(output_md, 'w', encoding='utf8') as f:
                    f.write(markdown_content)
                output_files["markdown"] = str(Path(output_md).resolve())
                print(f"Markdown content exported to: {output_md}")

            if not save_pdf:
                return {"ok": True, "doc_key": doc_key, "files": output_files}
            
            # Generate PDF
            project_title = adapter.get_project_title(html_all_content)
            output_pdf = adapter.get_output_filename(html_all_content)
            
            # Check if file is open
            if is_file_open(output_pdf):
                print(f"\nThe output file '{output_pdf}' is already open in another process.")
                print("Please close it and try again.")
                return {
                    "ok": False,
                    "doc_key": doc_key,
                    "files": output_files,
                    "error": f"The output file '{output_pdf}' is already open.",
                }
            
            # Generate PDF
            print("--------------------------------------------------------")
            print("Converting HTML to PDF...")
            pdf_generator = PDFGenerator()
            
            styles_path = Path(__file__).parent.parent.parent / "styles.css"
            pdf_generator.generate_pdf(
                html_all_content,
                output_pdf,
                project_title,
                str(styles_path)
            )
            
            print(f"\n✓ Successfully created: {output_pdf}")
            output_files["pdf"] = str(Path(output_pdf).resolve())
            return {"ok": True, "doc_key": doc_key, "files": output_files}
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
            traceback.print_exc()
            return {
                "ok": False,
                "doc_key": doc_key,
                "files": output_files,
                "error": str(e),
            }
    
    def interactive_mode(self):
        """Run in interactive mode"""
        print("=" * 60)
        print("DocuBundle")
        print("=" * 60)
        
        docs = self.list_available_docs()
        
        while True:
            try:
                choice = input("\nEnter the number of the documentation to export (or 'q' to quit): ").strip()
                
                if choice.lower() == 'q':
                    print("Goodbye!")
                    break
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(docs):
                    doc_key = docs[choice_num - 1]
                    doc_name = self.config_loader.get_doc_name(doc_key)
                    
                    print(f"\nYou selected: {doc_name}")
                    export_html = input("Export HTML as well? (y/n): ").strip().lower() == 'y'
                    save_md = input("Export Markdown as well? (y/n): ").strip().lower() == 'y'
                    
                    self.export_documentation(doc_key, export_html, save_md)
                    
                    # Ask if user wants to export another
                    another = input("\nExport another documentation? (y/n): ").strip().lower()
                    if another != 'y':
                        break
                else:
                    print(f"Please enter a number between 1 and {len(docs)}")
            except ValueError:
                print("Please enter a valid number or 'q' to quit")
            except KeyboardInterrupt:
                print("\n\nInterrupted by user. Goodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")


def main():
    """Run the CLI and return a process exit code."""
    cli = ExportCLI()

    parser = argparse.ArgumentParser(
        prog="docubundle",
        add_help=False,
        description="Export documentation to PDF, HTML, and Markdown",
    )
    parser.add_argument("doc_key", nargs="?", help="Documentation source key")
    parser.add_argument("--html", "--save-html", dest="save_html", action="store_true",
                        help="Also save the rendered HTML output")
    parser.add_argument("--save-md", action="store_true",
                        help="Also save the source documentation as Markdown")
    parser.add_argument("--json", action="store_true",
                        help="Write machine-readable JSON to standard output")
    parser.add_argument("--no-interactive", action="store_true",
                        help="Do not prompt; requires a documentation source or 'list'")
    parser.add_argument("--no-pdf", action="store_true",
                        help="Skip PDF generation (requires --save-html or --save-md)")
    parser.add_argument("-h", "--help", action="help", help="Show this help message and exit")
    args = parser.parse_args()

    if args.doc_key is None:
        if args.no_interactive or args.json:
            parser.error("--no-interactive/--json requires a documentation source or 'list'")
        cli.interactive_mode()
        return 0
    elif args.doc_key.lower() == "list":
        if args.json:
            sources = [
                {"key": key, "name": cli.config_loader.get_doc_name(key)}
                for key in cli.config_loader.list_available_docs()
            ]
            print(json.dumps({"ok": True, "sources": sources}))
        else:
            cli.list_available_docs()
        return 0
    else:
        doc_key = args.doc_key.lower()
        available_docs = cli.config_loader.list_available_docs()
        if doc_key not in available_docs:
            error = {
                "ok": False,
                "error": f"Unknown documentation source: {args.doc_key}",
                "available_sources": available_docs,
            }
            if args.json:
                print(json.dumps(error))
            else:
                print(error["error"], file=sys.stderr)
                print("Available sources:", ', '.join(available_docs), file=sys.stderr)
            return 2

        if args.json:
            with redirect_stdout(sys.stderr):
                result = cli.export_documentation(
                    doc_key,
                    export_html=args.save_html,
                    save_md=args.save_md,
                    save_pdf=not args.no_pdf,
                )
            print(json.dumps(result))
        else:
            result = cli.export_documentation(
                doc_key,
                export_html=args.save_html,
                save_md=args.save_md,
                save_pdf=not args.no_pdf,
            )
        return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

