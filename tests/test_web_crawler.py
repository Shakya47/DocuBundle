import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.core.web_crawler import CrawlError, WebCrawler


class FakeResponse:
    def __init__(self, status_code, text="", content_type="text/html", headers=None):
        self.status_code = status_code
        self.text = text
        self.headers = {"Content-Type": content_type}
        self.headers.update(headers or {})
        self.is_redirect = 300 <= status_code < 400
        self.is_permanent_redirect = status_code in (301, 308)

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError("HTTP {}".format(self.status_code))


class WebCrawlerTests(unittest.TestCase):
    def test_crawls_only_the_requested_path_and_preserves_nested_pages(self):
        pages = {
            "https://example.com/robots.txt": FakeResponse(
                404, content_type="text/plain"
            ),
            "https://example.com/handbook/": FakeResponse(
                200,
                '<html><title>Handbook</title><main><h1>Handbook</h1>'
                '<a href="/handbook/story">Story</a>'
                '<a href="/handbook/marketing/ownership">Ownership</a>'
                '<a href="/handbook/missing">Missing</a>'
                '<a href="/handbookish/outside">Outside</a>'
                '<a href="mailto:hello@example.com">Email</a></main></html>',
            ),
            "https://example.com/handbook/story": FakeResponse(
                200, "<main><h1>Story</h1><p>Our story.\x00</p></main>"
            ),
            "https://example.com/handbook/marketing/ownership": FakeResponse(
                200, "<main><h1>Ownership</h1><p>Team ownership.</p></main>"
            ),
            "https://example.com/handbook/missing": FakeResponse(404),
        }
        crawler = WebCrawler(request_delay=0)
        try:
            with tempfile.TemporaryDirectory() as output_dir:
                with patch.object(
                    crawler.session, "get", side_effect=lambda url, **_: pages[url]
                ):
                    count = crawler.crawl(
                        "https://example.com/handbook/", output_dir, max_pages=4
                    )

                self.assertEqual(count, 3)
                self.assertIn("Handbook", (Path(output_dir) / "index.md").read_text())
                story = (Path(output_dir) / "story.md").read_text()
                self.assertIn("Our story", story)
                self.assertNotIn("\x00", story)
                self.assertIn(
                    "Team ownership",
                    (Path(output_dir) / "marketing" / "ownership.md").read_text(),
                )
                self.assertFalse((Path(output_dir) / "outside.md").exists())
        finally:
            crawler.close()

    def test_stops_when_robots_disallows_the_requested_path(self):
        crawler = WebCrawler(request_delay=0)
        response = FakeResponse(
            200, "User-agent: *\nDisallow: /handbook", "text/plain"
        )
        try:
            with tempfile.TemporaryDirectory() as output_dir:
                with patch.object(crawler.session, "get", return_value=response):
                    with self.assertRaisesRegex(CrawlError, "robots.txt disallows"):
                        crawler.crawl("https://example.com/handbook", output_dir)
        finally:
            crawler.close()

    def test_stops_on_a_verification_page(self):
        crawler = WebCrawler(request_delay=0)
        responses = [
            FakeResponse(404, content_type="text/plain"),
            FakeResponse(200, "<html>Verify that you are human</html>"),
        ]
        try:
            with tempfile.TemporaryDirectory() as output_dir:
                with patch.object(
                    crawler.session, "get", side_effect=responses
                ):
                    with self.assertRaisesRegex(CrawlError, "does not bypass verification"):
                        crawler.crawl("https://example.com/handbook", output_dir)
        finally:
            crawler.close()


if __name__ == "__main__":
    unittest.main()
