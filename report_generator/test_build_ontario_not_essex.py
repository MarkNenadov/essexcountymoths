from build_ontario_not_essex import card_html, not_yet_seen, to_species

RESULT = {
    "count": 16825,
    "taxon": {
        "id": 47641,
        "name": "Acleris cervinana",
        "preferred_common_name": None,
        "iconic_taxon_name": "Insecta",
        "wikipedia_url": None,
        "default_photo": {
            "license_code": None,
            "medium_url": "https://static.inaturalist.org/photos/47641390/medium.jpg",
        },
    },
}


def test_species_does_not_carry_a_photo() -> None:
    assert "photo_url" not in to_species(RESULT)


def test_card_renders_no_image() -> None:
    card = card_html(to_species(RESULT))
    assert "<img" not in card
    assert "inaturalist.org/photos" not in card


def moth(taxon_id: int, name: str) -> dict:
    return {"count": 1, "taxon": {"id": taxon_id, "name": name, "ancestor_ids": [47157, taxon_id]}}


def test_not_yet_seen_excludes_taxa_seen_in_essex() -> None:
    seen, unseen = moth(1, "Hypena scabra"), moth(2, "Syngrapha abstrusa")
    assert not_yet_seen([seen, unseen], essex=[seen]) == [unseen]


def test_not_yet_seen_excludes_species_whose_group_was_seen_in_essex() -> None:
    species, group = moth(203342, "Xestia c-nigrum"), moth(1120872, "Xestia c-nigrum")
    assert not_yet_seen([species], essex=[group]) == []
