"""Read the saved iNaturalist species counts shared by both reports."""

import json
from pathlib import Path

DATA_FOLDER = Path(__file__).parent / "data"
LEPIDOPTERA_ID = 47157  # moths + butterflies
BUTTERFLIES_ID = 47922  # superfamily Papilionoidea, excluded to keep moths only


def load_results(prefix: str, folder: Path = DATA_FOLDER) -> list[dict]:
    """Load the `results` of every saved `prefix` page, checking that none are missing."""
    pages = [json.loads(path.read_text()) for path in sorted(folder.glob(f"{prefix}[0-9]*.json"))]
    if not pages:
        raise FileNotFoundError(f"no {prefix}*.json files in {folder.resolve()}")
    results = [result for page in pages for result in page["results"]]
    found = len({result["taxon"]["id"] for result in results})
    expected = pages[-1]["total_results"]
    if found != expected:
        raise ValueError(f"{prefix}*.json has {found} distinct taxa, expected {expected}")
    return results


def is_moth(result: dict) -> bool:
    """True for Lepidoptera that are not butterflies (Papilionoidea)."""
    ancestors = result["taxon"].get("ancestor_ids", [])
    return LEPIDOPTERA_ID in ancestors and BUTTERFLIES_ID not in ancestors
