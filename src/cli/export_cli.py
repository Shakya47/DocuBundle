"""CLI interface for exporting documentation"""
import sys
import argparse
import json
import traceback
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
import re

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.core.config_loader import DocConfig
from src.core.pdf_generator import PDFGenerator
from src.core.file_utils import is_file_open
from src.core.web_crawler import WebCrawler
from src.adapters.base_adapter import BaseAdapter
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
    
    def export_documentation(self, doc_key, export_html=False, save_md=False, save_pdf=False):
        """Export documentation for a given source"""
        output_files = {}
        export_html, save_md, save_pdf = self._default_export_formats(
            export_html, save_md, save_pdf
        )

        try:
            adapter = self.get_adapter(doc_key)
            adapter.clone_repository()
            return self._export_adapter(
                adapter, doc_key, export_html, save_md, save_pdf, output_files
            )

        except Exception as e:
            print(f"\n✗ Error: {e}")
            traceback.print_exc()
            return {
                "ok": False,
                "doc_key": doc_key,
                "files": output_files,
                "error": str(e),
            }

    def export_documentation_from_url(
        self, url, export_html=False, save_md=False, save_pdf=False, max_pages=200
    ):
        """Crawl and export public documentation under a URL path."""
        parsed_url = urlsplit(url)
        path = parsed_url.path.strip("/") or "documentation"
        doc_key = re.sub(
            r"[^a-zA-Z0-9_-]+",
            "_",
            "{}_{}".format(parsed_url.hostname or "website", path),
        ).strip("_").lower()
        output_files = {}
        export_html, save_md, save_pdf = self._default_export_formats(
            export_html, save_md, save_pdf
        )

        crawler = WebCrawler()
        try:
            with TemporaryDirectory(prefix="docubundle-crawl-") as source_dir:
                page_count = crawler.crawl(url, source_dir, max_pages=max_pages)
                config = {
                    "name": "{} documentation".format(
                        (parsed_url.hostname or "Website").replace(".", " ").title()
                    ),
                    "docs_dir": "",
                    "repo_url": url,
                    "branch": "web",
                    "change_img_url": False,
                }
                adapter = BaseAdapter(config, doc_key)
                adapter.repo_dir = source_dir
                result = self._export_adapter(
                    adapter, doc_key, export_html, save_md, save_pdf, output_files
                )
                result["pages_crawled"] = page_count
                return result
        except Exception as error:
            print("\n✗ Error: {}".format(error))
            traceback.print_exc()
            return {
                "ok": False,
                "doc_key": doc_key,
                "files": output_files,
                "error": str(error),
            }
        finally:
            crawler.close()

    @staticmethod
    def _default_export_formats(export_html, save_md, save_pdf):
        if not (export_html or save_md or save_pdf):
            return export_html, True, save_pdf
        return export_html, save_md, save_pdf

    @staticmethod
    def _export_adapter(adapter, doc_key, export_html, save_md, save_pdf, output_files):
        html_all_content = None
        if export_html or save_pdf:
            adapter.initialize_image_handler()
            print("--------------------------------------------------------")
            print("Converting documentation to HTML...")
            html_all_content, _, _ = adapter.process_files()
            print("Converted all documentation to HTML.")

            if export_html:
                output_html = "{}_output.html".format(doc_key)
                with open(output_html, "w", encoding="utf8") as output_file:
                    output_file.write(html_all_content)
                output_files["html"] = str(Path(output_html).resolve())
                print("HTML content exported to: {}".format(output_html))

        if save_md:
            output_md = "{}_output.md".format(doc_key)
            markdown_content = adapter.get_markdown_content()
            with open(output_md, "w", encoding="utf8") as output_file:
                output_file.write(markdown_content)
            output_files["markdown"] = str(Path(output_md).resolve())
            print("Markdown content exported to: {}".format(output_md))

        if not save_pdf:
            return {"ok": True, "doc_key": doc_key, "files": output_files}

        project_title = adapter.get_project_title(html_all_content)
        output_pdf = adapter.get_output_filename(html_all_content)
        if is_file_open(output_pdf):
            print("\nThe output file '{}' is already open.".format(output_pdf))
            print("Please close it and try again.")
            return {
                "ok": False,
                "doc_key": doc_key,
                "files": output_files,
                "error": "The output file '{}' is already open.".format(output_pdf),
            }

        print("--------------------------------------------------------")
        print("Converting HTML to PDF...")
        styles_path = Path(__file__).parent.parent.parent / "styles.css"
        PDFGenerator().generate_pdf(
            html_all_content, output_pdf, project_title, str(styles_path)
        )
        print("\n✓ Successfully created: {}".format(output_pdf))
        output_files["pdf"] = str(Path(output_pdf).resolve())
        return {"ok": True, "doc_key": doc_key, "files": output_files}
    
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
                    export_html = input("Save HTML? (y/n): ").strip().lower() == 'y'
                    save_md = input("Save Markdown? (y/n): ").strip().lower() == 'y'
                    save_pdf = input("Save PDF? (y/n): ").strip().lower() == 'y'
                    
                    self.export_documentation(
                        doc_key, export_html, save_md, save_pdf
                    )
                    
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
        description="Export documentation to Markdown by default, or select HTML/PDF outputs",
    )
    parser.add_argument("doc_key", nargs="?", help="Documentation source key")
    parser.add_argument(
        "crawl_url", nargs="?",
        help="URL path to crawl when the source key is 'crawl'",
    )
    parser.add_argument("--save-html", action="store_true",
                        help="Save the rendered HTML output")
    parser.add_argument("--save-md", action="store_true",
                        help="Save the source documentation as Markdown")
    parser.add_argument("--save-pdf", action="store_true",
                        help="Generate a PDF")
    parser.add_argument("--json", action="store_true",
                        help="Write machine-readable JSON to standard output")
    parser.add_argument("--no-interactive", action="store_true",
                        help="Do not prompt; requires a documentation source or 'list'")
    parser.add_argument(
        "--max-pages", type=int, default=200,
        help="Maximum pages for a crawl (1-1000; default: 200)",
    )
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
        if doc_key == "crawl":
            if not args.crawl_url:
                parser.error("'crawl' requires a URL path")
            if not 1 <= args.max_pages <= 1000:
                parser.error("--max-pages must be between 1 and 1000")
            if args.json:
                with redirect_stdout(sys.stderr):
                    result = cli.export_documentation_from_url(
                        args.crawl_url,
                        export_html=args.save_html,
                        save_md=args.save_md,
                        save_pdf=args.save_pdf,
                        max_pages=args.max_pages,
                    )
                print(json.dumps(result))
            else:
                result = cli.export_documentation_from_url(
                    args.crawl_url,
                    export_html=args.save_html,
                    save_md=args.save_md,
                    save_pdf=args.save_pdf,
                    max_pages=args.max_pages,
                )
            return 0 if result["ok"] else 1
        if args.crawl_url:
            parser.error("A URL is only accepted after the 'crawl' command")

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
                    save_pdf=args.save_pdf,
                )
            print(json.dumps(result))
        else:
            result = cli.export_documentation(
                doc_key,
                export_html=args.save_html,
                save_md=args.save_md,
                save_pdf=args.save_pdf,
            )
        return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

