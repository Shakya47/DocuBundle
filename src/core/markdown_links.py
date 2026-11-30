"""Rewrite source-relative Markdown links for combined exports."""
import os
import re
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit


_LINK_PATTERN = re.compile(
    r"(?P<image>!)\[(?P<label>(?:\\.|[^\]])*)\]"
    r"\((?P<destination><[^>]+>|[^)\s]+)(?P<suffix>\s+[\"'][^)]*[\"'])?\)"
    r"|(?<!\!)\[(?P<plain_label>(?:\\.|[^\]])*)\]"
    r"\((?P<plain_destination><[^>]+>|[^)\s]+)(?P<plain_suffix>\s+[\"'][^)]*[\"'])?\)"
)
_FENCE_PATTERN = re.compile(r"^\s*(```+|~~~+)")


def _github_repository(repo_url):
    parsed = urlsplit(repo_url)
    if parsed.hostname not in ("github.com", "www.github.com"):
        return None

    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) < 2:
        return None

    repository_name = parts[1]
    if repository_name.endswith(".git"):
        repository_name = repository_name[:-4]
    return parts[0], repository_name


def _find_target_file(source_file, destination_path, repo_root):
    decoded_path = unquote(destination_path).replace("/", os.sep)
    target = (Path(source_file).parent / decoded_path).resolve()
    root = Path(repo_root).resolve()

    try:
        if os.path.commonpath((str(root), str(target))) != str(root):
            return None
    except ValueError:
        return None

    candidates = [target]
    if not target.suffix:
        candidates.extend(
            target.with_suffix(extension) for extension in (".md", ".mdx")
        )
    if target.is_dir() or not target.suffix:
        candidates.extend(
            target / ("index" + extension) for extension in (".md", ".mdx")
        )

    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def _rewrite_destination(destination, is_image, source_file, repo_root, config):
    wrapped = destination.startswith("<") and destination.endswith(">")
    raw_destination = destination[1:-1] if wrapped else destination
    parsed = urlsplit(raw_destination)

    if parsed.scheme or parsed.netloc or not parsed.path:
        return destination

    target_file = _find_target_file(source_file, parsed.path, repo_root)
    repository = _github_repository(config.get("repo_url", ""))
    if target_file is None or repository is None:
        return destination

    owner, name = repository
    relative_path = target_file.relative_to(Path(repo_root).resolve()).as_posix()
    branch = config.get("branch", "main")
    if is_image:
        base_url = "https://raw.githubusercontent.com/{}/{}/{}/{}".format(
            quote(owner), quote(name), quote(branch, safe="/"),
            quote(relative_path, safe="/"),
        )
    else:
        base_url = "https://github.com/{}/{}/blob/{}/{}".format(
            quote(owner), quote(name), quote(branch, safe="/"),
            quote(relative_path, safe="/"),
        )

    rewritten = urlunsplit(("", "", base_url, parsed.query, parsed.fragment))
    return "<{}>".format(rewritten) if wrapped else rewritten


def rewrite_relative_links(markdown, source_file, repo_root, config):
    """Make links to existing relative source files independent of flattening."""
    output = []
    in_fence = False

    for line in markdown.splitlines(keepends=True):
        fence_match = _FENCE_PATTERN.match(line)
        if fence_match:
            in_fence = not in_fence
            output.append(line)
            continue
        if in_fence:
            output.append(line)
            continue

        def replace_link(match):
            is_image = bool(match.group("image"))
            destination = match.group("destination") or match.group("plain_destination")
            suffix = match.group("suffix") or match.group("plain_suffix") or ""
            label = match.group("label") or match.group("plain_label")
            prefix = "!" if is_image else ""
            new_destination = _rewrite_destination(
                destination, is_image, source_file, repo_root, config
            )
            return "{}[{}]({}{})".format(prefix, label, new_destination, suffix)

        output.append(_LINK_PATTERN.sub(replace_link, line))

    return "".join(output)
