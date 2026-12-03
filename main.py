"""CLI entry point for the web crawler.

Usage: uv run main.py URL [max_concurrency] [max_pages]
"""

import asyncio
import sys

from crawl import crawl_site_async
from json_report import write_json_report

# Defaults when the optional arguments are not given on the command line.
DEFAULT_MAX_CONCURRENCY = 1
DEFAULT_MAX_PAGES = None  # None means: no limit


async def main() -> int:
    if len(sys.argv) < 2:
        print("no website provided")
        return 1
    if len(sys.argv) > 4:
        print("too many arguments provided")
        return 1
    base_url = sys.argv[1]
    try:
        max_concurrency = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_MAX_CONCURRENCY
        max_pages = int(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_MAX_PAGES
    except ValueError:
        print("max_concurrency and max_pages must be integers")
        return 1
    print(f"starting crawl of: {base_url}")
    page_data = await crawl_site_async(
        base_url, max_concurrency=max_concurrency, max_pages=max_pages
    )
    print(f"found {len(page_data)} pages:")
    write_json_report(page_data)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
