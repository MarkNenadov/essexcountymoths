import json
from pathlib import Path

import pytest

from species_counts import load_results


def write_page(folder: Path, number: int, taxon_ids: list[int], total: int) -> None:
    results = [{"count": 1, "taxon": {"id": taxon_id}} for taxon_id in taxon_ids]
    page = {"total_results": total, "results": results}
    (folder / f"essex{number}.json").write_text(json.dumps(page))


def test_load_results_reads_every_page(tmp_path: Path) -> None:
    for number in range(1, 5):
        write_page(tmp_path, number, [number], total=4)
    results = load_results("essex", tmp_path)
    assert {r["taxon"]["id"] for r in results} == {1, 2, 3, 4}


def test_load_results_rejects_incomplete_data(tmp_path: Path) -> None:
    write_page(tmp_path, 1, [1], total=2)
    with pytest.raises(ValueError, match="expected 2"):
        load_results("essex", tmp_path)


def test_load_results_rejects_missing_data(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_results("essex", tmp_path)
