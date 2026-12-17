**Revised public files (2026).** The interactive map shows regional averages. Constituency vote shares require a separate local input. Read [the referendum notes](REFERENDUM.md) before reuse. The published findings are unchanged.

# Did Beeching's cuts make places vote Leave?

Railway closures of 1955 to 1975 and the 2016 EU referendum in Great Britain. Every closed and surviving station placed in its 2010 Westminster constituency; the share of each seat's 1955 stations that closed by 1975 set against the estimated Leave vote, with a pre-registered analysis plan, placebos, matching and a town-level design.

Interactive page: https://maps.tristanhotham.com/beeching-leave/
Paper: https://doi.org/10.5281/zenodo.25341909
Blog post: https://blog.tristanhotham.com/2026/10/31/beeching-leave/
Code and data: https://github.com/Tristan-Hotham/beeching-leave

## Headline results

- 3,206 of the 5,616 stations open in 1955 in the 618 constituencies studied closed between 1955 and 1975 (peak year 1964, 556 closures in the source lists).
- Raw association: 0.64 (95% CI 0.28 to 0.99) percentage points of Leave per 10 points of closure share; the top third of seats by closures voted Leave by 5.2 points more than the bottom third.
- Region fixed effects alone remove 83% of it. Main pre-registered model (region, density spline, distance to a city, 1955 rail density, 11 census shares; SEs clustered by council): -0.06 (95% CI -0.19 to 0.06), N = 618. Per SD of closures: -0.22 (-0.65 to 0.21); an equivalence test rules out effects of 1 point per SD.
- Placebos: closures before 1950 -0.07 (95% CI -0.25 to 0.11); closures later reopened 0.01 (95% CI -0.25 to 0.27).
- Other outcomes (adjusted): UKIP 2015 0.05 (95% CI -0.08 to 0.18); Brexit Party 2019 0.04 (95% CI -0.11 to 0.20); Reform UK 2024 0.02 (95% CI -0.12 to 0.16).
- Towns: 643 towns (2,000 to 100,000 people, England and Wales) that lost every station vs 981 that kept one: -0.15 points (95% CI -0.53 to 0.23).
- 13 planned robustness checks: none positive and significant; one (closures 1963 to 1970 only) negative, -0.16 (95% CI -0.27 to -0.04).

These are associations from an observational, cross-sectional design. The main model conditions on 2011 composition, which the closures may themselves have shaped; it rules out a direct trace of the closures beyond the kind of place they produced, not every pathway.

## Files

| File | What it is |
|---|---|
| `index.html`, `js/page.js`, `img/` | Interactive page (MapLibre, OpenFreeMap Positron base map) |
| `data/web/` | Simplified constituency polygons, stations and towns for the map |
| `data/constituencies.csv` | 632 GB seats: station counts by period, closure shares, UKIP 2015, Brexit 2019, Reform 2024 (approx.), 2011 census controls, council cluster |
| `data/towns.csv` | Built-up areas with railway group, 2021 population and the 2010 seat containing their centre |
| Station layers | Separate tables for local reconstruction with join_stations.py. See LICENCES.md. |
| `data/results.json` | Statistical results with named vote examples and small groups omitted |
| `data/model_tables.json` | Full coefficient tables |
| `code/` | Numbered pipeline (see below) |
| `NOTES.md` | Pre-registered analysis plan (written before outcome models), log and verified references |




| `header.png` | Social card 1200 x 630 |

## Method in brief

- Stations open in 1955 = closed-list entries with a closure year of 1955 or later + National Rail stations open in 1975. Closure share = closures 1955 to 1975 / stations open in 1955.
- Stations placed by point in polygon (2010 boundaries, PCON13); points up to 2 km offshore to the nearest seat.
- Outcome: Hanretty's estimated Leave share (counted ward results where available).
- OLS with region fixed effects, natural spline of log density, log distance to a city of 100,000+, log 1955 stations per km2, 11 census shares; SEs clustered by 2013 local authority (largest overlap).
- Checks: pre-1950 and reversed-closure placebos, counted-results subset, dropping areas with unparsed station lists, density deciles, weights, England only, county clusters, Cook's distance, alternative exposures, leave-one-region-out, Mahalanobis matching with bias correction, town-level design.

## Private reproduction

Read REFERENDUM.md first. The numbered scripts describe the research workflow and need separately sourced inputs. Keep local outputs private. Publication packaging scripts are excluded. The interactive assets are in the repository. The paper accompanies the Zenodo archive.

```
python3 code/01_build.py      # stations to seats, outcomes, controls, towns
python3 code/02_models.py     # all models
python3 code/03_results.py    # results.json
python3 code/04_figures.py    # paper and blog figures
python3 code/05_paper.py      # paper PDF (DOI=10.5281/zenodo.N to fill the DOI)
python3 code/06_site_data.py  # web map data (needs mapshaper)
python3 code/07_build_site.py # index.html
python3 code/08_header.py     # header.png
python3 reddit/collage.py     # collage and GIF


node code/qa.js               # screenshots (Playwright)
```

Inputs (paths in `code/common.py`): the beeching-cuts study data (closed_stations.csv, open_stations.csv, towns.csv); parlitools exports leave_votes_west.csv and census_11.csv; BES 2019 results; PCON13 and LAD13 boundaries (GeoJSON); the elections-since-1832 candidates and contests. Python 3 with pandas, numpy, scipy, statsmodels, geopandas, matplotlib; xelatex and bibtex.

## Sources and licences

- Closed stations: Wikipedia, "List of closed railway stations in Great Britain" (CC BY-SA 4.0), placed with Wikidata (CC0) and OpenStreetMap (ODbL), via Hotham (2026), Did Beeching Kill Your Town?, doi:10.5281/zenodo.23727114.
- National Rail stations: uk-railway-stations by David Wheatley (ODbL).
- Leave estimates: Hanretty, C. (2017), Journal of Elections, Public Opinion and Parties 27(4), 466-483, via the parlitools R package (Evan Odell). Census 2011 by constituency: ONS and NRS (Open Government Licence v3.0).
- 2019 results: British Election Study constituency results. 2015 and 2024 results: elections-since-1832 dataset.
- Boundaries: ONS/OS Westminster constituencies and local authorities 2013 (OGL; contains OS data © Crown copyright).
- Base map: OpenFreeMap, © OpenStreetMap contributors.

Run python join_stations.py to recreate `data/stations.csv` locally. See LICENCES.md for the distinct terms of each station layer before creating or sharing any combined output. Other data, text and figures: CC BY 4.0. Code: MIT (see `LICENSE`).

## Citation

Hotham, T. (2026). Did Beeching's Cuts Make Places Vote Leave? Railway Closures of 1955 to 1975 and the Geography of the 2016 Referendum. Zenodo. https://doi.org/10.5281/zenodo.25341909

I wrote the text, with drafting and editing assistance from Claude (Anthropic), which also helped prepare the analysis code. I reviewed and checked all text and results.
