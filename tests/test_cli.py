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

    def test_markdown_export_can_skip_pdf_generation(self):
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
                        result = cli.export_documentation(
                            "nextjs", save_md=True, save_pdf=False
                        )
                pdf_generator.assert_not_called()
            finally:
                os.chdir(original_directory)

        self.assertTrue(result["ok"])
        self.assertIn("markdown", result["files"])

    def test_no_pdf_requires_an_alternate_output_before_cloning(self):
        cli = ExportCLI()
        with patch.object(cli, "get_adapter") as get_adapter:
            result = cli.export_documentation("nextjs", save_pdf=False)

        self.assertFalse(result["ok"])
        self.assertIn("--save-html or --save-md", result["error"])
        get_adapter.assert_not_called()


if __name__ == "__main__":
    unittest.main()
