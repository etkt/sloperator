"""CLI entry point for the web crawler.

Usage: uv run main.py BASE_URL
"""

import asyncio
import sys

from crawl import crawl_site_async

# How many pages may be fetched at the same time. Start at 1 to verify
# correctness, then bump to 3, 5, or 10 to see the crawl run faster.
MAX_CONCURRENCY = 1


async def main() -> int:
    if len(sys.argv) < 2:
        print("no website provided")
        return 1
    if len(sys.argv) > 2:
        print("too many arguments provided")
        return 1
    base_url = sys.argv[1]
    print(f"starting crawl of: {base_url}")
    page_data = await crawl_site_async(base_url, max_concurrency=MAX_CONCURRENCY)
    print(f"found {len(page_data)} pages:")
    for data in page_data.values():
        print(data)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
