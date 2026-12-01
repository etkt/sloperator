"""CLI entry point for the web crawler.

Usage: uv run main.py BASE_URL
"""

import sys

from crawl import get_html


def main() -> int:
    if len(sys.argv) < 2:
        print("no website provided")
        return 1
    if len(sys.argv) > 2:
        print("too many arguments provided")
        return 1
    base_url = sys.argv[1]
    print(f"starting crawl of: {base_url}")
    print(get_html(base_url))
    return 0


if __name__ == "__main__":
    sys.exit(main())
