"""Download today's pages of the list and write them here. Standard library only."""

import json
import os
import sys
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

PAGES = {"README.md", "europe.md", "other-roles.md"}
MIN_JOBS = 100  # far fewer means that something broke: keep yesterday's list


def main() -> None:
    try:
        with urllib.request.urlopen(os.environ["LIST_URL"], timeout=60) as response:
            data = json.load(response)
    except Exception as exc:
        sys.exit(f"The list cannot be read: {type(exc).__name__}")

    pages = data["pages"]
    age = datetime.now(UTC) - datetime.fromisoformat(data["generatedAt"])
    if age > timedelta(hours=36):
        sys.exit(f"The list is {age} old")
    if set(pages) != PAGES:
        sys.exit(f"Unexpected pages: {sorted(pages)}")
    jobs = sum(
        line.startswith("| [")
        for name in ("README.md", "other-roles.md")
        for line in pages[name].splitlines()
    )
    if jobs < MIN_JOBS:
        sys.exit(f"Only {jobs} jobs")
    for name, text in pages.items():
        Path(name).write_text(text, encoding="utf-8")
    print(f"{jobs} jobs, crawled {data['generatedAt']}")


if __name__ == "__main__":
    main()
