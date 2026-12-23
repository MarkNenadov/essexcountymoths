# Species Reports generator

Builds the two pages linked from "Species Reports" on the home page. Both use
iNaturalist species counts.

| Page | Script | Shows |
| --- | --- | --- |
| `/least-sighted/` | `build_least_sighted.py` | Essex County moths with 3 or fewer sightings, fewest first |
| `/ontario-not-essex/` | `build_ontario_not_essex.py` | Ontario moths with no Essex County record, alphabetically |

## Refresh the pages

Run from the repo root. Only the Python standard library is needed.

```sh
python3 report_generator/fetch_species_counts.py
python3 report_generator/build_least_sighted.py
python3 report_generator/build_ontario_not_essex.py
```

The build scripts write straight to each page's `index.html`. Edit the scripts,
not the pages, or the next refresh will overwrite the change.

## Run the tests

```sh
cd report_generator && python3 -m pytest
```

## Good to know

- `data/` holds the downloaded API responses. It is not committed, so run the
  fetch script first on a fresh clone. The queries are in that script.
- The build stops with an error if any downloaded taxa are missing.
- Cards have no photos because many iNaturalist default photos are
  all-rights-reserved.
- Species are left out of `/ontario-not-essex/` when Essex has a record of a
  species group with the same name, such as *Xestia c-nigrum*.
- Essex totals here are lower than on the home page leaderboard, which counts
  the whole project. The reports also limit it to the Essex County place.
- `.vercelignore` keeps this folder off the public site.
