import tempfile
import unittest
from pathlib import Path

from src.adapters.base_adapter import BaseAdapter


class MarkdownExportTests(unittest.TestCase):
    def test_export_rewrites_existing_relative_links_and_ignores_assets(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            docs_dir = repo_root / "docs" / "guide"
            docs_dir.mkdir(parents=True)
            (docs_dir / "intro.mdx").write_text(
                "[Next](./next.mdx#setup)\n"
                "![Diagram](../images/diagram.png)\n"
                "[External](https://example.com/docs)\n"
                "```md\n[Code](./next.mdx)\n```\n",
                encoding="utf-8",
            )
            (docs_dir / "next.mdx").write_text("# Next\n", encoding="utf-8")
            image_dir = repo_root / "docs" / "images"
            image_dir.mkdir()
            (image_dir / "diagram.png").write_bytes(b"image")
            (docs_dir / "metadata.json").write_text("{}", encoding="utf-8")

            adapter = BaseAdapter(
                {
                    "docs_dir": "docs",
                    "repo_url": "https://github.com/example/project.git",
                    "branch": "main",
                },
                "example",
            )
            adapter.repo_dir = str(repo_root)

            output = adapter.get_markdown_content()

            self.assertIn(
                "https://github.com/example/project/blob/main/docs/guide/next.mdx#setup",
                output,
            )
            self.assertIn(
                "https://raw.githubusercontent.com/example/project/main/docs/images/diagram.png",
                output,
            )
            self.assertIn("[External](https://example.com/docs)", output)
            self.assertIn("[Code](./next.mdx)", output)
            self.assertNotIn("metadata", output)


if __name__ == "__main__":
    unittest.main()
