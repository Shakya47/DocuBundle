"""Polite crawler for public, same-origin documentation pages."""
import posixpath
import re
import sys
import time
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import requests
import yaml
from bs4 import BeautifulSoup, NavigableString, Tag


USER_AGENT = (
    "DocuBundle/1.0 (+https://github.com/Shakya47/DocuBundle; "
    "documentation export)"
)
_BLOCK_PAGE_MARKERS = (
    "complete the captcha",
    "solve the captcha",
    "captcha verification",
    "captcha challenge",
    "verify you are human",
    "verify that you are human",
    "checking your browser",
    "unusual traffic",
    "challenge-platform",
)


class CrawlError(RuntimeError):
    """Raised when a crawl cannot safely or completely continue."""


class WebCrawler:
    """Crawl a public URL subtree while respecting its robots.txt policy."""

    def __init__(self, request_delay=1.0, timeout=15):
        self.request_delay = request_delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
        })
        self._last_request_at = None
        self._robots = None
        self._origin = None
        self._root_path = None

    def close(self):
        self.session.close()

    def crawl(self, start_url, output_dir, max_pages=200):
        """Save Markdown for HTML pages beneath start_url into output_dir."""
        if not isinstance(max_pages, int) or not 1 <= max_pages <= 1000:
            raise CrawlError("max_pages must be between 1 and 1000.")

        root_url = self._normalize_url(start_url)
        root = urlsplit(root_url)
        if not root.hostname:
            raise CrawlError("Provide an absolute HTTP or HTTPS URL to crawl.")

        self._origin = (root.scheme, root.hostname.lower(), root.port)
        self._root_path = root.path.rstrip("/") or "/"
        self._load_robots(root_url)
        if not self._robots.can_fetch(USER_AGENT, root_url):
            raise CrawlError("robots.txt disallows crawling the requested path.")

        queue = [root_url]
        queued = {root_url}
        visited = set()
        pages_saved = 0
        saved_targets = set()
        output_root = Path(output_dir).resolve()
        output_root.mkdir(parents=True, exist_ok=True)

        while queue and pages_saved < max_pages:
            page_url = queue.pop(0)
            if page_url in visited:
                continue
            visited.add(page_url)

            response = self._request(page_url)
            if self._is_verification_page(response):
                raise CrawlError(
                    "The site presented a CAPTCHA or verification page. "
                    "Crawling stopped; DocuBundle does not bypass verification."
                )

            if response.is_redirect or response.is_permanent_redirect:
                destination = response.headers.get("Location")
                if destination:
                    resolved = urljoin(page_url, destination)
                    if urlsplit(resolved).scheme.lower() in ("http", "https"):
                        redirected_url = self._normalize_url(resolved)
                        if self._is_in_scope(redirected_url):
                            self._enqueue(redirected_url, queue, queued)
                continue

            if response.status_code in (401, 403, 429):
                raise CrawlError(
                    "The site refused or rate-limited the crawl "
                    "(HTTP {}). Crawling stopped.".format(response.status_code)
                )
            if response.status_code == 404:
                if not pages_saved:
                    raise CrawlError(
                        "The requested documentation path returned HTTP 404."
                    )
                print(
                    "Warning: skipping missing linked page {}".format(page_url),
                    file=sys.stderr,
                )
                continue
            try:
                response.raise_for_status()
            except requests.RequestException as error:
                raise CrawlError(
                    "Could not fetch {}: {}".format(page_url, error)
                ) from error

            content_type = response.headers.get("Content-Type", "").lower()
            if "html" not in content_type:
                continue

            soup = BeautifulSoup(response.text, "html.parser")
            page_markdown, links = self._page_markdown(soup, page_url)
            relative_path = self._relative_markdown_path(page_url)
            if relative_path not in saved_targets:
                target = output_root / relative_path
                target.parent.mkdir(parents=True, exist_ok=True)
                try:
                    target.resolve().relative_to(output_root)
                except ValueError as error:
                    raise CrawlError(
                        "A page URL resolved outside the output folder."
                    ) from error
                target.write_text(page_markdown, encoding="utf-8")
                saved_targets.add(relative_path)
                pages_saved += 1

            for link in links:
                self._enqueue(link, queue, queued)

        if queue:
            raise CrawlError(
                "The crawl reached the {}-page limit with pages still queued. "
                "Increase --max-pages to export the full section.".format(max_pages)
            )
        if not pages_saved:
            raise CrawlError("No HTML documentation pages were found at that path.")
        return pages_saved

    def _normalize_url(self, url):
        parsed = urlsplit(url)
        if parsed.scheme.lower() not in ("http", "https") or not parsed.hostname:
            raise CrawlError("Provide an absolute HTTP or HTTPS URL to crawl.")
        if parsed.username or parsed.password:
            raise CrawlError("URLs containing embedded credentials are not supported.")
        path = parsed.path or "/"
        path = posixpath.normpath(path)
        if parsed.path.endswith("/") and path != "/":
            path += "/"
        return urlunsplit((parsed.scheme.lower(), parsed.netloc, path, "", ""))

    def _load_robots(self, root_url):
        root = urlsplit(root_url)
        robots_url = urlunsplit((root.scheme, root.netloc, "/robots.txt", "", ""))
        response = self._request(robots_url)
        if self._is_verification_page(response):
            raise CrawlError(
                "The site's robots.txt request returned a verification page. "
                "Crawling stopped."
            )
        if response.is_redirect or response.is_permanent_redirect:
            raise CrawlError(
                "robots.txt redirects, so the crawl policy cannot be verified. "
                "Crawling stopped."
            )
        if response.status_code == 404:
            robots_text = ""
        elif response.status_code >= 400:
            raise CrawlError(
                "Could not read robots.txt (HTTP {}). Crawling stopped.".format(
                    response.status_code
                )
            )
        else:
            robots_text = response.text

        parser = RobotFileParser()
        parser.set_url(robots_url)
        parser.parse(robots_text.splitlines())
        self._robots = parser

    def _request(self, url):
        if self._last_request_at is not None:
            remaining = self.request_delay - (time.monotonic() - self._last_request_at)
            if remaining > 0:
                time.sleep(remaining)
        try:
            response = self.session.get(
                url, timeout=self.timeout, allow_redirects=False
            )
        except requests.RequestException as error:
            raise CrawlError("Could not fetch {}: {}".format(url, error)) from error
        self._last_request_at = time.monotonic()
        return response

    @staticmethod
    def _is_verification_page(response):
        body = response.text[:200000].lower()
        return any(marker in body for marker in _BLOCK_PAGE_MARKERS)

    def _is_in_scope(self, url):
        parsed = urlsplit(url)
        if (
            parsed.scheme,
            (parsed.hostname or "").lower(),
            parsed.port,
        ) != self._origin:
            return False
        if self._root_path == "/":
            return True
        path = parsed.path.rstrip("/") or "/"
        return path == self._root_path or path.startswith(self._root_path + "/")

    def _enqueue(self, url, queue, queued):
        if (
            self._is_in_scope(url)
            and url not in queued
            and self._robots.can_fetch(USER_AGENT, url)
        ):
            suffix = Path(urlsplit(url).path).suffix.lower()
            if not suffix or suffix in (".html", ".htm"):
                queued.add(url)
                queue.append(url)

    def _relative_markdown_path(self, page_url):
        path = unquote(urlsplit(page_url).path)
        if self._root_path != "/":
            path = path[len(self._root_path):]
        path = path.strip("/")
        components = path.split("/") if path else []
        if any(
            component in ("", ".", "..")
            or "/" in component
            or "\\" in component
            or "\x00" in component
            for component in components
        ):
            raise CrawlError("A page URL contains an unsafe path.")
        if not components:
            return Path("index.md")

        last = components[-1]
        suffix = Path(last).suffix.lower()
        if suffix in (".html", ".htm"):
            components[-1] = Path(last).stem + ".md"
        elif suffix:
            raise CrawlError("A non-document URL was queued for crawling.")
        else:
            components[-1] += ".md"
        return Path(*components)

    def _page_markdown(self, soup, page_url):
        title = self._page_title(soup, page_url)
        description_tag = soup.find("meta", attrs={"name": "description"})
        description = (
            description_tag.get("content", "").strip()
            if description_tag else ""
        )
        content = soup.find("main") or soup.find("article") or soup.body or soup
        for element in content.find_all(
            ["nav", "footer", "script", "style", "noscript", "form", "button"]
        ):
            element.decompose()

        links = []
        for anchor in soup.find_all("a", href=True):
            resolved = urljoin(page_url, anchor["href"])
            if urlsplit(resolved).scheme.lower() not in ("http", "https"):
                continue
            destination = self._normalize_url(resolved)
            if self._is_in_scope(destination):
                links.append(destination)

        markdown_body = normalize_markdown_whitespace(
            _render_children(content, page_url)
        ).strip()
        frontmatter = yaml.safe_dump(
            {"title": title, "description": description},
            allow_unicode=True,
            sort_keys=False,
        ).strip()
        return "---\n{}\n---\n\n{}\n".format(frontmatter, markdown_body), links

    @staticmethod
    def _page_title(soup, page_url):
        for selector, attribute in (
            ('meta[property="og:title"]', "content"),
            ("h1", None),
            ("title", None),
        ):
            element = soup.select_one(selector)
            if element:
                value = element.get(attribute) if attribute else element.get_text(" ", strip=True)
                if value:
                    return value.strip()
        segment = urlsplit(page_url).path.rstrip("/").split("/")[-1]
        return segment.replace("-", " ").replace("_", " ").title() or "Documentation"


def _render_children(node, page_url, list_depth=0):
    output = []
    for child in node.children:
        if isinstance(child, NavigableString):
            output.append(str(child))
        elif isinstance(child, Tag):
            output.append(_render_tag(child, page_url, list_depth))
    return "".join(output)


def _render_tag(tag, page_url, list_depth):
    name = tag.name.lower()
    if name in ("script", "style", "noscript", "svg", "iframe"):
        return ""
    if name in ("h1", "h2", "h3", "h4", "h5", "h6"):
        level = int(name[1])
        return "\n\n{} {}\n\n".format(
            "#" * level, _render_children(tag, page_url, list_depth).strip()
        )
    if name in ("p", "div", "section", "article", "blockquote"):
        content = _render_children(tag, page_url, list_depth).strip()
        if not content:
            return ""
        if name == "blockquote":
            content = "\n".join("> " + line for line in content.splitlines())
        return "\n\n{}\n\n".format(content)
    if name == "br":
        return "  \n"
    if name == "hr":
        return "\n\n---\n\n"
    if name in ("strong", "b"):
        return "**{}**".format(_render_children(tag, page_url, list_depth).strip())
    if name in ("em", "i"):
        return "*{}*".format(_render_children(tag, page_url, list_depth).strip())
    if name == "code" and tag.parent and tag.parent.name != "pre":
        return "`{}`".format(tag.get_text())
    if name == "pre":
        code = tag.find("code")
        text = code.get_text() if code else tag.get_text()
        language = ""
        if code:
            classes = code.get("class", [])
            language = next(
                (value.split("-", 1)[1] for value in classes if value.startswith("language-")),
                "",
            )
        return "\n\n```{}\n{}\n```\n\n".format(language, text.rstrip())
    if name == "a":
        text = _render_children(tag, page_url, list_depth).strip()
        href = tag.get("href", "")
        if not href:
            return text
        return "[{}]({})".format(text or href, urljoin(page_url, href))
    if name == "img":
        source = tag.get("src") or tag.get("data-src")
        if not source:
            return ""
        return "![{}]({})".format(
            tag.get("alt", ""), urljoin(page_url, source)
        )
    if name in ("ul", "ol"):
        lines = []
        ordered = name == "ol"
        for index, item in enumerate(tag.find_all("li", recursive=False), 1):
            nested = item.find_all(["ul", "ol"], recursive=False)
            for child_list in nested:
                child_list.extract()
            item_text = _render_children(item, page_url, list_depth + 1).strip()
            marker = "{}. ".format(index) if ordered else "- "
            lines.append("{}{}{}".format("  " * list_depth, marker, item_text))
            for child_list in nested:
                rendered = _render_tag(child_list, page_url, list_depth + 1).strip()
                if rendered:
                    lines.append(rendered)
        return "\n\n{}\n\n".format("\n".join(lines))
    if name == "li":
        return _render_children(tag, page_url, list_depth)
    if name == "table":
        return "\n\n{}\n\n".format(str(tag))
    if name in ("header", "aside"):
        return _render_children(tag, page_url, list_depth)
    return _render_children(tag, page_url, list_depth)


def normalize_markdown_whitespace(markdown):
    markdown = markdown.replace("\x00", "")
    return re.sub(r"\n{3,}", "\n\n", markdown)
