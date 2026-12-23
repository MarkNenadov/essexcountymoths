#!/usr/bin/env python3
"""Build a static HTML page of least-sighted species (count <= MAX_COUNT) from iNaturalist JSON pages."""

import html
from pathlib import Path

from species_counts import is_moth, load_results

ESSEX_PREFIX = "essex"
MAX_COUNT = 3
PER_PAGE = 50
OUTPUT = Path(__file__).parent.parent / "least-sighted" / "index.html"


def to_species(result: dict) -> dict:
    """Extract the display fields we need from a single result record."""
    # Photos are deliberately omitted: many iNaturalist default photos are
    # all-rights-reserved, so the cards link out to iNaturalist instead.
    taxon = result["taxon"]
    return {
        "count": result["count"],
        "scientific_name": taxon.get("name", "Unknown"),
        "common_name": taxon.get("preferred_common_name"),
        "group": taxon.get("iconic_taxon_name"),
        "inat_url": f"https://www.inaturalist.org/taxa/{taxon['id']}",
        "wikipedia_url": taxon.get("wikipedia_url"),
    }


def card_html(species: dict) -> str:
    """Render one species as a card."""
    common = species["common_name"] or species["scientific_name"]
    sci = species["scientific_name"]
    sci_line = f'<div class="sci">{html.escape(sci)}</div>' if species["common_name"] else ""
    group = species["group"] or "Other"
    count = species["count"]
    sightings = f"{count} sighting" if count == 1 else f"{count} sightings"
    links = f'<a href="{species["inat_url"]}" target="_blank" rel="noopener">iNaturalist</a>'
    if species["wikipedia_url"]:
        links += f' · <a href="{html.escape(species["wikipedia_url"])}" target="_blank" rel="noopener">Wikipedia</a>'
    search = html.escape(f"{common} {sci}".lower(), quote=True)
    return f"""\
      <article class="card" data-count="{count}" data-search="{search}">
        <div class="body">
          <div class="sightings">{sightings}</div>
          <div class="name">{html.escape(common)}</div>
          {sci_line}
          <div class="group">{html.escape(group)}</div>
          <div class="links">{links}</div>
        </div>
      </article>"""


def build() -> None:
    species = [
        to_species(r) for r in load_results(ESSEX_PREFIX) if r["count"] <= MAX_COUNT and is_moth(r)
    ]
    # Sort least-sighted first; tie-break alphabetically by common/scientific name.
    species.sort(key=lambda s: (s["count"], (s["common_name"] or s["scientific_name"]).lower()))

    by_count = {}
    for s in species:
        by_count.setdefault(s["count"], 0)
        by_count[s["count"]] += 1
    summary = " · ".join(f"{c}: {by_count[c]}" for c in sorted(by_count))

    cards = "\n".join(card_html(s) for s in species)

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Least-Sighted Essex County, ON Moth Species (≤ {MAX_COUNT} sightings)</title>
<style>
  :root {{ color-scheme: light dark; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    background: #0f1115; color: #e7e9ee; line-height: 1.4;
  }}
  header {{ padding: 2rem 1.25rem 1rem; max-width: 1200px; margin: 0 auto; }}
  h1 {{ margin: 0 0 .35rem; font-size: 1.6rem; }}
  .back {{ display: inline-block; margin-bottom: .6rem; color: #60a5fa; text-decoration: none; font-size: .9rem; }}
  .back:hover {{ text-decoration: underline; }}
  .sub {{ color: #9aa3b2; font-size: .95rem; }}
  .grid {{
    display: grid; gap: 1rem; padding: 1.25rem; max-width: 1200px; margin: 0 auto;
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  }}
  .card {{
    background: #161922; border: 1px solid #232733; border-radius: 12px; overflow: hidden;
    display: flex; flex-direction: column;
  }}
  .card[hidden] {{ display: none; }}
  .sightings {{
    margin-bottom: .45rem; font-size: .72rem; font-weight: 700;
    color: #fca5a5; text-transform: uppercase; letter-spacing: .04em;
  }}
  .body {{ padding: .7rem .8rem .85rem; }}
  .name {{ font-weight: 600; font-size: .95rem; }}
  .sci {{ font-style: italic; color: #9aa3b2; font-size: .82rem; }}
  .group {{ margin-top: .35rem; font-size: .72rem; color: #7c8597; text-transform: uppercase; letter-spacing: .04em; }}
  .links {{ margin-top: .5rem; font-size: .8rem; }}
  .links a {{ color: #60a5fa; text-decoration: none; }}
  .links a:hover {{ text-decoration: underline; }}
  .pager {{
    display: flex; justify-content: center; align-items: center; gap: 1rem;
    padding: .5rem 1.25rem 0; max-width: 1200px; margin: 0 auto;
  }}
  .pager button {{
    padding: .45rem .9rem; border-radius: 8px; border: 1px solid #2a2f3a;
    background: #161922; color: #cfd5e1; cursor: pointer; font-size: .85rem;
  }}
  .pager button:disabled {{ opacity: .4; cursor: default; }}
  .pager .status {{ color: #9aa3b2; font-size: .85rem; min-width: 13rem; text-align: center; }}
  .search-bar {{ max-width: 1200px; margin: 0 auto; padding: .75rem 1.25rem 0; }}
  .search-bar input {{
    width: 100%; padding: .55rem .8rem; border-radius: 8px;
    border: 1px solid #2a2f3a; background: #161922; color: #e7e9ee; font-size: .9rem;
  }}
  .search-bar input::placeholder {{ color: #6b7280; }}
  footer {{ text-align: center; color: #6b7280; font-size: .8rem; padding: 2rem 1rem 3rem; }}
</style>
</head>
<body>
<header>
  <a class="back" href="/">‹ Essex County Moths</a>
  <h1>Least-Sighted Essex County, ON Moth Species</h1>
  <div class="sub">
    Species with {MAX_COUNT} or fewer sightings, fewest first.
    {len(species)} species · sightings — {summary}
  </div>
</header>
<div class="search-bar">
  <input id="search" type="search" placeholder="Filter by common or scientific name…" autocomplete="off">
</div>
<nav class="pager">
  <button id="prev">‹ Prev</button>
  <span class="status" id="status"></span>
  <button id="next">Next ›</button>
</nav>
<main>
  <div class="grid" id="grid">
{cards}
  </div>
</main>
<footer>Built from iNaturalist species-count data.</footer>
<script>
  const PER_PAGE = {PER_PAGE};
  const allCards = [...document.querySelectorAll('.card')];
  const search = document.getElementById('search');
  const prev = document.getElementById('prev');
  const next = document.getElementById('next');
  const status = document.getElementById('status');
  let page = 0;
  let filtered = allCards;

  function totalPages() {{
    return Math.max(1, Math.ceil(filtered.length / PER_PAGE));
  }}

  function render() {{
    if (page > totalPages() - 1) page = totalPages() - 1;
    const start = page * PER_PAGE;
    const end = start + PER_PAGE;
    allCards.forEach(card => {{ card.hidden = true; }});
    filtered.slice(start, end).forEach(card => {{ card.hidden = false; }});
    status.textContent = `Page ${{page + 1}} of ${{totalPages()}} · ${{filtered.length}} species`;
    prev.disabled = page === 0;
    next.disabled = page >= totalPages() - 1;
    window.scrollTo({{ top: 0 }});
  }}

  function applyFilter() {{
    const query = search.value.trim().toLowerCase();
    filtered = query
      ? allCards.filter(card => card.dataset.search.includes(query))
      : allCards;
    page = 0;
    render();
  }}

  search.addEventListener('input', applyFilter);
  prev.addEventListener('click', () => {{ if (page > 0) {{ page--; render(); }} }});
  next.addEventListener('click', () => {{ if (page < totalPages() - 1) {{ page++; render(); }} }});
  render();
</script>
</body>
</html>
"""
    OUTPUT.write_text(page)
    print(f"Wrote {OUTPUT} with {len(species)} species (count <= {MAX_COUNT}).")


if __name__ == "__main__":
    build()
