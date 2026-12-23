from build_least_sighted import card_html, to_species

RESULT = {
    "count": 2,
    "taxon": {
        "id": 233867,
        "name": "Xylotype arcadia",
        "preferred_common_name": "Acadian Sallow",
        "iconic_taxon_name": "Insecta",
        "wikipedia_url": "https://en.wikipedia.org/wiki/Xylotype_arcadia",
        "default_photo": {
            "license_code": None,
            "medium_url": "https://static.inaturalist.org/photos/1/medium.jpg",
        },
    },
}


def test_species_does_not_carry_a_photo() -> None:
    assert "photo_url" not in to_species(RESULT)


def test_card_renders_no_image() -> None:
    card = card_html(to_species(RESULT))
    assert "<img" not in card
    assert "inaturalist.org/photos" not in card


def test_card_shows_sighting_count_as_text() -> None:
    assert '<div class="sightings">2 sightings</div>' in card_html(to_species(RESULT))


def test_card_uses_singular_for_one_sighting() -> None:
    card = card_html(to_species({**RESULT, "count": 1}))
    assert '<div class="sightings">1 sighting</div>' in card
