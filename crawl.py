"""URL crawling utilities."""

import re
from typing import TypedDict
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup, Tag

_PERCENT_ENCODING = re.compile(r"%[0-9a-fA-F]{2}")

# Both defaults are dropped because the scheme itself is stripped.
_DEFAULT_PORTS = {80, 443}

# Identifies the crawler to the servers we visit.
USER_AGENT = "BootCrawler/1.0"


class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]


def _lowercase_percent_encoding(text: str) -> str:
    """Lowercase the hex digits of every percent-encoding (RFC 3986)."""

    def _lower(match: re.Match[str]) -> str:
        return match.group(0).lower()

    return _PERCENT_ENCODING.sub(_lower, text)


def _normalized_query(query: str) -> str:
    """Return ``query`` with its parameters sorted by key, then value."""
    params = []
    for pair in query.split("&"):
        if not pair:
            continue
        key, _, value = pair.partition("=")
        params.append((key, value))
    if not params:
        return ""
    params.sort()
    return "&".join(f"{key}={value}" if value else key for key, value in params)


def normalize_url(url: str) -> str:
    """Normalize a URL into a canonical form for same-page comparison.

    - The scheme is stripped, so ``http://`` and ``https://`` compare equal.
    - The host is lowercased; ``www`` is preserved.
    - Default ports (80, 443) are removed; other ports are kept.
    - The path is preserved verbatim, case included, with trailing
      slashes removed.
    - Query parameters are sorted by key, then value; an empty query is
      removed.
    - The fragment is removed (it does not change which page is served).
    - Percent-encoding hex digits are lowercased.
    """
    if not url:
        return ""

    parts = urlsplit(url)

    if parts.netloc:
        host = parts.hostname or ""
        if parts.port is not None and parts.port not in _DEFAULT_PORTS:
            host = f"{host}:{parts.port}"
        path = parts.path
        query = parts.query
    else:
        # No authority component, e.g. an already-normalized
        # "example.com/blog". urlsplit may misparse text before ":" as a
        # scheme, so work from the raw string instead.
        host = ""
        path = url.partition("#")[0]
        path, _, query = path.partition("?")

    # Fragments are dropped by construction above; no need to rejoin them.
    path = _lowercase_percent_encoding(path).rstrip("/")
    normalized_query = _lowercase_percent_encoding(_normalized_query(query))

    result = f"{host}{path}"
    if normalized_query:
        result = f"{result}?{normalized_query}"
    return result


def get_heading_from_html(html: str) -> str:
    """Return the first <h1>'s text, falling back to the first <h2>.

    Returns an empty string if the document contains neither tag.
    """
    soup = BeautifulSoup(html, "html.parser")
    for tag_name in ("h1", "h2"):
        heading = soup.find(tag_name)
        if isinstance(heading, Tag):
            # Collapse whitespace runs so text split across nested tags, such
            # as "Hello <span>World</span>", stays "Hello World" instead of
            # "HelloWorld" (get_text(strip=True) would drop the separator).
            return " ".join(heading.get_text().split())
    return ""


def get_first_paragraph_from_html(html: str) -> str:
    """Return the text of the first <p>, preferring one inside <main>.

    When a <main> tag is present, only <p> tags inside it are considered
    (an empty result is returned if it contains none); without <main>, the
    first <p> in the document wins. Returns an empty string if no <p> is
    found at all.
    """
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main")
    scope: Tag = main if isinstance(main, Tag) else soup
    paragraph = scope.find("p")
    if isinstance(paragraph, Tag):
        return " ".join(paragraph.get_text().split())
    return ""


def extract_page_data(html: str, page_url: str) -> PageData:
    """Extract the crawl-relevant data from a page.

    ``url`` is page_url passed through unchanged. ``heading`` and
    ``first_paragraph`` follow the get_heading_from_html /
    get_first_paragraph_from_html contracts; all five keys are always
    present, with empty string / empty list values when nothing is found.
    ``outgoing_links`` and ``image_urls`` are the <a> href and <img> src
    values resolved to absolute URLs against page_url, in document order,
    un-normalized.
    """
    soup = BeautifulSoup(html, "html.parser")
    image_urls: list[str] = []
    for img in soup.find_all("img"):
        src = img.get("src")
        if isinstance(src, str) and src:
            image_urls.append(urljoin(page_url, src))
    return PageData(
        url=page_url,
        heading=get_heading_from_html(html),
        first_paragraph=get_first_paragraph_from_html(html),
        outgoing_links=get_urls_from_html(html, page_url),
        image_urls=image_urls,
    )


def get_urls_from_html(html: str, base_url: str) -> list[str]:
    """Return every <a> href as an absolute URL, in document order.

    Relative, root-relative, and protocol-relative hrefs are resolved
    against ``base_url``. Anchors without an href attribute (or with an
    empty one) are skipped. Results are not normalized.
    """
    soup = BeautifulSoup(html, "html.parser")
    urls: list[str] = []
    for anchor in soup.find_all("a"):
        href = anchor.get("href")
        if isinstance(href, str) and href:
            urls.append(urljoin(base_url, href))
    return urls


def get_html(url: str) -> str:
    """Fetch the HTML of ``url``.

    Raises requests.exceptions.HTTPError for error status codes (400+)
    and ValueError if the response is not text/html. Other failures
    (DNS, connection refused, timeouts, ...) propagate as
    requests.exceptions.RequestException.
    """
    response = requests.get(url, headers={"User-Agent": USER_AGENT})
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "").lower()
    if "text/html" not in content_type:
        raise ValueError(f"{url} is not an HTML page (content-type: {content_type or 'missing'})")
    return response.text


def crawl_page(
    base_url: str,
    current_url: str | None = None,
    page_data: dict[str, PageData] | None = None,
) -> None:
    """Recursively crawl every page on base_url's domain.

    Extracted data is stored in ``page_data``, keyed by normalized URL, so
    each page is fetched at most once. Links that leave the domain are
    skipped. Fetch errors are printed and the offending URL is skipped.
    """
    if current_url is None:
        current_url = base_url
    if page_data is None:
        page_data = {}

    # Stay on the site we were asked to crawl.
    if urlsplit(current_url).hostname != urlsplit(base_url).hostname:
        return

    normalized = normalize_url(current_url)
    if normalized in page_data:
        return

    print(f"  crawling: {current_url}")
    try:
        html = get_html(current_url)
    except (requests.RequestException, ValueError) as error:
        print(f"  skipping {current_url}: {error}")
        return

    page_data[normalized] = extract_page_data(html, current_url)

    for link in page_data[normalized]["outgoing_links"]:
        crawl_page(base_url, link, page_data)
