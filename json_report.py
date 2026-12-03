"""JSON reporting for crawled page data."""

import json

from crawl import PageData


def write_json_report(page_data: dict[str, PageData], filename: str = "report.json") -> None:
    """Write the page records of ``page_data`` to ``filename`` as a JSON list.

    The list holds one object per page (the dictionary values), sorted by
    the page's url, and is indented for readability.
    """
    pages = sorted(page_data.values(), key=lambda p: p["url"])
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(pages, f, indent=2)
