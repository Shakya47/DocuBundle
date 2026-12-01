import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.cli.export_cli import ExportCLI

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def run_cli(self, *arguments):
        return subprocess.run(
            [sys.executable, "export.py", *arguments],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
        )

    def test_json_source_listing_is_machine_readable(self):
        result = self.run_cli("list", "--json", "--no-interactive")

        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertTrue(any(source["key"] == "nextjs" for source in payload["sources"]))
        self.assertEqual(result.stderr, "")

    def test_unknown_source_returns_json_and_nonzero_exit(self):
        result = self.run_cli("not-a-source", "--json", "--no-interactive")

        self.assertEqual(result.returncode, 2)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["ok"])
        self.assertIn("available_sources", payload)

    def test_default_export_is_markdown_without_html_or_pdf(self):
        class FakeAdapter:
            def clone_repository(self):
                pass

            def initialize_image_handler(self):
                raise AssertionError("Markdown-only export should skip image setup")

            def process_files(self):
                raise AssertionError("Markdown-only export should skip HTML rendering")

            def get_markdown_content(self):
                return "# Source\n"

        cli = ExportCLI()
        original_directory = os.getcwd()
        with tempfile.TemporaryDirectory() as output_directory:
            try:
                os.chdir(output_directory)
                with patch.object(cli, "get_adapter", return_value=FakeAdapter()):
                    with patch("src.cli.export_cli.PDFGenerator") as pdf_generator:
                        result = cli.export_documentation("nextjs")
                pdf_generator.assert_not_called()
            finally:
                os.chdir(original_directory)

        self.assertTrue(result["ok"])
        self.assertIn("markdown", result["files"])

    def test_pdf_output_is_opt_in(self):
        class FakeAdapter:
            def clone_repository(self):
                pass

            def initialize_image_handler(self):
                pass

            def process_files(self):
                return "<html></html>", "", ""

            def get_project_title(self, html_content):
                return "Example"

            def get_output_filename(self, html_content):
                return "example.pdf"

        cli = ExportCLI()
        original_directory = os.getcwd()
        with tempfile.TemporaryDirectory() as output_directory:
            try:
                os.chdir(output_directory)
                with patch.object(cli, "get_adapter", return_value=FakeAdapter()):
                    with patch("src.cli.export_cli.is_file_open", return_value=False):
                        with patch("src.cli.export_cli.PDFGenerator") as pdf_generator:
                            result = cli.export_documentation(
                                "nextjs", save_pdf=True
                            )
                pdf_generator.return_value.generate_pdf.assert_called_once()
            finally:
                os.chdir(original_directory)

        self.assertTrue(result["ok"])
        self.assertIn("pdf", result["files"])
        self.assertNotIn("markdown", result["files"])

    def test_cli_has_only_explicit_format_flags(self):
        result = self.run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--save-md", result.stdout)
        self.assertIn("--save-html", result.stdout)
        self.assertIn("--save-pdf", result.stdout)
        self.assertNotIn("--no-pdf", result.stdout)
        self.assertNotIn("--html,", result.stdout)

    def test_url_crawl_uses_the_existing_markdown_export_pipeline(self):
        class FakeCrawler:
            def crawl(self, url, output_dir, max_pages):
                Path(output_dir, "story.md").write_text(
                    "---\ntitle: Story\ndescription: A story\n---\n\nOur story.\n",
                    encoding="utf-8",
                )
                return 1

            def close(self):
                pass

        cli = ExportCLI()
        original_directory = os.getcwd()
        with tempfile.TemporaryDirectory() as output_directory:
            try:
                os.chdir(output_directory)
                with patch("src.cli.export_cli.WebCrawler", return_value=FakeCrawler()):
                    result = cli.export_documentation_from_url(
                        "https://example.com/handbook",
                    )
                markdown_file = Path(result["files"]["markdown"])
                self.assertIn("Our story.", markdown_file.read_text(encoding="utf-8"))
            finally:
                os.chdir(original_directory)

        self.assertTrue(result["ok"])
        self.assertEqual(result["pages_crawled"], 1)


if __name__ == "__main__":
    unittest.main()
