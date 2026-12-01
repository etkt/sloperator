"""CLI entry point for the web crawler.

Usage: uv run main.py BASE_URL
"""

import sys


def main() -> int:
    if len(sys.argv) < 2:
        print("no website provided")
        return 1
    if len(sys.argv) > 2:
        print("too many arguments provided")
        return 1
    print(f"starting crawl of: {sys.argv[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
