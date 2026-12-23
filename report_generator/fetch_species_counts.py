#!/usr/bin/env python3
"""Download fresh iNaturalist species counts for the Essex County moth reports."""

import json
import time
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from species_counts import DATA_FOLDER

API_URL = "https://api.inaturalist.org/v1/observations/species_counts"
PER_PAGE = 500
SECONDS_BETWEEN_REQUESTS = 1

ESSEX_MOTHS = {"place_id": "27585", "project_id": "moths-of-essex-county-ontario"}
# Lepidoptera in Ontario, without the butterfly groups.
ONTARIO_MOTHS = {"place_id": "6883", "taxon_id": "47157", "without_taxon_id": "47224,47654"}


def request_page(query: dict[str, str], page: int) -> dict:
    """Request one page of species counts from iNaturalist."""
    time.sleep(SECONDS_BETWEEN_REQUESTS)
    parameters = urlencode({**query, "per_page": PER_PAGE, "page": page})
    with urlopen(f"{API_URL}?{parameters}", timeout=60) as response:
        return json.load(response)


def fetch_pages(get_page: Callable[[int], dict]) -> list[dict]:
    """Collect pages until they hold every result the API says exists."""
    pages: list[dict] = []
    collected = 0
    while not pages or collected < pages[-1]["total_results"]:
        number = len(pages) + 1
        page = get_page(number)
        if not page["results"]:
            raise ValueError(f"page {number} is empty, but only {collected} of {page['total_results']} were collected")
        pages.append(page)
        collected += len(page["results"])
    return pages


def save_pages(pages: list[dict], folder: Path, prefix: str) -> None:
    """Replace the folder's saved `prefix` pages with these ones."""
    for leftover in folder.glob(f"{prefix}[0-9]*.json"):
        leftover.unlink()
    for number, page in enumerate(pages, start=1):
        (folder / f"{prefix}{number}.json").write_text(json.dumps(page, ensure_ascii=False, separators=(",", ":")))
    print(f"Saved {pages[-1]['total_results']} taxa in {len(pages)} pages to {folder.name}/{prefix}*.json")


def main() -> None:
    """Download everything first, so a failed request leaves the saved data alone."""
    essex = fetch_pages(lambda page: request_page(ESSEX_MOTHS, page))
    ontario = fetch_pages(lambda page: request_page(ONTARIO_MOTHS, page))
    DATA_FOLDER.mkdir(exist_ok=True)
    save_pages(essex, DATA_FOLDER, "essex")
    save_pages(ontario, DATA_FOLDER, "ontario")


if __name__ == "__main__":
    main()
