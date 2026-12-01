"""CLI entry point for the web crawler.

Usage: uv run main.py BASE_URL
"""

import sys

from crawl import crawl_page


def main() -> int:
    if len(sys.argv) < 2:
        print("no website provided")
        return 1
    if len(sys.argv) > 2:
        print("too many arguments provided")
        return 1
    base_url = sys.argv[1]
    print(f"starting crawl of: {base_url}")
    page_data = {}
    crawl_page(base_url, base_url, page_data)
    print(f"found {len(page_data)} pages:")
    for data in page_data.values():
        print(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
