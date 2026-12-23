import json
from pathlib import Path

import pytest

from fetch_species_counts import fetch_pages, save_pages


def fake_page(page: int, total: int, size: int) -> dict:
    return {"total_results": total, "page": page, "results": [{"count": 1}] * size}


def test_fetches_until_every_result_is_collected() -> None:
    sizes = {1: 500, 2: 500, 3: 500, 4: 1}
    pages = fetch_pages(lambda page: fake_page(page, 1501, sizes[page]))
    assert [page["page"] for page in pages] == [1, 2, 3, 4]


def test_rejects_an_empty_page_before_the_total_is_reached() -> None:
    with pytest.raises(ValueError, match="page 2"):
        fetch_pages(lambda page: fake_page(page, 600, 500 if page == 1 else 0))


def test_save_removes_leftover_pages_but_keeps_other_files(tmp_path: Path) -> None:
    for name in ("essex1.json", "essex2.json", "ontario1.json"):
        (tmp_path / name).write_text("{}")
    save_pages([fake_page(1, 1, 1)], tmp_path, "essex")
    assert sorted(path.name for path in tmp_path.iterdir()) == ["essex1.json", "ontario1.json"]
    assert json.loads((tmp_path / "essex1.json").read_text())["total_results"] == 1
