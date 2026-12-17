# Reuse and source credits

The station input is supplied in separate layers with a local reconstruction script. Wikipedia-derived station history is CC BY-SA 4.0. OpenStreetMap-derived coordinates and the National Rail station list are ODbL 1.0. Other sources are identified separately. A reconstructed combined database does not carry a blanket CC BY grant.
Run python join_stations.py to reconstruct data/stations.csv locally. The script checks the original file hash. Each row_number is a technical key for that file only. The constituency code is assigned by point-in-polygon analysis. The web GeoJSON is generated in step 6 and is not a separate file in this archive.

- history.csv uses the English Wikipedia closed station lists and linked article names (CC BY-SA 4.0). Names, companies, dates and links were selected and standardised. Reopening flags use matching against the National Rail input. See the linked predecessor for sources.
- national_rail.csv and rail_coordinates.csv use David Wheatley’s [uk-railway-stations](https://github.com/davwheat/uk-railway-stations) (ODbL 1.0). Status in 1975 is derived from historical matches. osm_coordinates.csv uses © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
- wikidata_coordinates.csv and wikidata_additions.csv use Wikidata (CC0). os_open_names_coordinates.csv contains OS data © Crown copyright and database right 2026, Open Government Licence v3.0.
- Coordinate provenance was traced to geo_method in [the predecessor dataset](https://zenodo.org/records/23727114). Do not infer that a local join or a generated web layer is licensed under either licence alone. Check the relevant source conditions before redistribution.


## Source terms

Read the file-specific notices in LICENSE and the source credits in README.md together. The record-level licence applies only to material the author can license. The rights in third-party code, illustrations, source data and database extracts remain with their respective holders. A reference to a source does not grant permission to republish it.

- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [ODbL](https://opendatacommons.org/licenses/odbl/1-0/)
- [MIT](https://opensource.org/license/mit)
- [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)

The web map uses matching files in data/web/ with the same base names and source terms as the CSV layers. The page joins the simplified map features in browser memory. Each web key equals row_number minus one.

## Referendum data

The vote layer contains regional means. Read [REFERENDUM.md](REFERENDUM.md) before reuse. The underlying constituency series is omitted.
