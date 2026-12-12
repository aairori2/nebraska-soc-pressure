# Research log

Running record of what was done and found in this project, newest first.

## 2026-12-11: Map page prepared for publishing

**`map.html`.** "Preliminary" label; range line (63,800–128,700 ha, 2.8–6.0 million tonnes of soil
carbon, 0–30 cm) computed from the CSVs; years labelled as detected conversion year, not a trend;
links to Limitations. Repository links replaced by on-site links. No change to method or numbers.

**`about.html` (new)** holds limitations, method and sources, built from `docs/limitations.md` and
`docs/methods.md` by `scripts/04_about_page.py`. Rerun the script after editing either document,
including when the spot-check result is added. **`figures/map_preview.png` (new)** is the link-preview
image (`scripts/05_preview_image.py`).

**Static map** re-rendered with new wording: "converted to cropland" instead of "plowed up", both ends
of the range in the headline and carbon figure, "Preliminary" in the subtitle and footer, repository
address removed. The map data are unchanged (identical 2 km density grid).

**Checks.** Script syntax, local links and anchors pass. Not yet viewed in a browser.

## 2026-12-07: Dependencies and spot-check sample

`requirements.txt` added, pinned from `.venv`. `scripts/spotcheck_sample.py` drew 50 points (25 per
stratum, seed 2026) from 709,418 conservative and 721,358 upper-bound-only pixels, as expected from
the county tables. Labelling is in progress.

## 2026-12-06: Nebraska-only raster, web tiles, interactive field map, static map

**Step 0** (`scripts/00_prepare_layers.sh`). Census TIGER 2018 counties downloaded to `raw/tiger2018/`;
`outputs/boundaries.gpkg` holds the 93 counties, the state outline and six neighbouring states. In a
copy of the 30 m raster, only the 0 pixels outside Nebraska were set to no data (255). Checks: codes
1–19 unchanged; area inside the state 200,329 km² against 200,328 km² TIGER land + water; original
file untouched (same checksum).

**Tiles** (`scripts/01_make_tiles.sh`). XYZ zoom 6–12, nearest neighbour, empty tiles skipped:
4,498 tiles, 19 MB in `tiles/fields/`, plus `index.json`. Each pixel stores the field_code, and the
page colours it, so colours and filters never need new tiles. At zoom 12 the tiles add up to
63,893 / 128,861 ha (+0.07 % against the raster).

**Interactive map** (`map.html`, linked from `index.html`). Leaflet 1.9.4 (vendored, checksum
verified); USGS imagery in greyscale; outside Nebraska dimmed. Zoomed out: counties shaded by
hectares or Mg C (fixed breaks shared by both runs). Zoomed in (from zoom 9): 30 m fields coloured by
period (2016–18, 2019–21, 2022–24), conservative solid, upper-bound-only faded, single-year filter,
county cards with both runs. Light theme by default with a dark toggle. All colour scales checked
for step separation, colour-blind safety and contrast; a 9-step year ramp failed, hence 3 periods.

**Static map** (`scripts/03_static_map.py` → `figures/nebraska_conversion_map.png`). Share of land
converted per 2 km cell (conservative), five bands from none to 5 % or more, in an editorial layout
(portrait, 2000 × 2424 px). Inset: the densest 12 × 32 km window of Cherry County (Sandhills),
381 ha, mostly centre-pivot circles converted in 2022–2024; Cherry has 1,269 ha converted, on soils
averaging 22.8 Mg C/ha (all land) against 40.7 statewide. The density grid is saved to
`outputs/conversion_share_2km.tif` for QGIS.

**Decisions.** Nebraska-only data everywhere; native Annual NLCD projection kept (`AEA WGS84`);
counties then fields as you zoom; density + inset for the static map; Cherry County inset to focus
on the Sandhills; editable SVG not committed (regenerate with the script).

**Next:** documentation (`docs/methods.md`, `docs/data_sources.md`, `data/README.md`, README, roadmap)
for the raster, tiles and maps; a dependency file; optional re-export of the raster with the 255 fix.

## 2026-12-05 (afternoon): Part 3b, county table and 30 m raster

**Step 6, county table.** Locally the table is now computed with `getInfo` and saved straight to
`data/FILE_NAME.csv`; in Colab, or if the direct request fails, it falls back to the Drive export.
The local `CONF_MIN = 50` run reproduced `data/nebraska_soc_conversion.csv` **byte for byte**
(no `git diff`). The `CONF_MIN = 0` file was not re-run locally.

**Step 9 (new), converted-fields raster.** Export of `field_code` (0 = not converted, 1–9 =
converted 2016–2024 upper bound only, 11–19 = also passes confidence ≥ 50, 255 = outside Nebraska)
to Drive as a COG. Result in `raw/nebraska_converted_fields_30m.tif` (not committed):
- 24,325 × 12,114 px, 30 m, Byte, LZW, COG with overviews, 4.9 MB
- On the native Annual NLCD grid (corner coordinates ≡ 15 m mod 30), no resampling
- Projection: native Annual NLCD `AEA WGS84`, the same Albers parameters as EPSG:5070 but WGS84
  datum instead of NAD83 (about 1–2 m apart in Nebraska). **Decision: keep native, not relabelled.**
- Pixel counts × 0.09 ha against the county CSVs: codes 11–19 = 63,848 ha (CSV 63,821, +0.04 %);
  codes 1–19 = 128,770 ha (CSV 128,736, +0.03 %); every year within 0.1 %. The small excess comes
  from edge pixels (clip vs county sums).

**Known issue in the raster in `raw/`.** Outside Nebraska is 0, not 255: Earth Engine fills
masked pixels with 0 even with `noData: 255`. Fixed in the notebook with
`.clip(nebraska).unmask(255)`, but not re-exported (two attempts ran old code, see below).
**Decision: keep the current raster for the map** (0 draws as transparent); the fix applies the
next time step 9 runs.

**Problems that cost time.**
- Editing the `.ipynb` on disk while it was open in VS Code: the editor kept running its old copy
  (step 3 project-ID error, two wasted raster exports). *File: Revert File* was not reliable;
  closing the tab without saving and reopening was. Rule from now on: close the notebook before
  the notebook file is edited.
- Step 9 KeyError: Earth Engine describes the NLCD projection as WKT (`wkt`), not `crs`. Fixed.
- Step 5 `getInfo` hit Earth Engine's 5-minute interactive limit once (`Computation timed out`);
  it had worked twice earlier the same day.

**Decision for the next session:** move from running notebook cells by hand to a script version of
the pipeline that runs from the terminal, so errors can be read and fixed directly. The notebook
stays as the readable Colab version.

**Next-session checklist**
1. Add a script (e.g. `scripts/run_local.py`) mirroring notebook steps 1–6 and 9, with the same
   expected-value checks; confirm it reproduces the two CSVs.
2. Re-export the raster with the 255 fix (from the script) when convenient; replace the file in `raw/`.
3. Document the raster and its native projection in `docs/methods.md`.
4. Part 4: final check of `git status`, push the branch, open a PR.
5. Map upgrade: XYZ tiles with gdal2tiles (zoom 6–12) into `tiles/`, then the interactive map.

## 2026-12-05 (morning): local setup, notebook runs in Colab and locally

**Local setup.** The notebook now runs on the Ubuntu laptop as well as in Colab: git, GDAL 3.12,
a project `.venv` (earthengine-api, geemap, pandas, geopandas, matplotlib) used as the VS Code
notebook kernel, and Earth Engine authenticated against the Cloud project `nebraska-soc-ee`.

**Notebook runs locally or in Colab** (`notebooks/nebraska_soc_conversion.ipynb`):
- Step 1: sets `IN_COLAB` by trying `import google.colab`; `ee.Authenticate()` runs only in Colab.
  Locally, the saved Earth Engine credentials are reused.
- Step 2: adds `REPO` (first folder upward that contains `.git`), `DATA_DIR = REPO/data` and
  `RAW_DIR = REPO/raw` (created if missing; `raw/` is gitignored).
- Steps 7–8: Colab reads the CSV from Drive and downloads it; locally they read and print
  `data/{FILE_NAME}.csv`.

**Problem and fix.** The first local run of step 3 failed with
`EEException: Project 'projects/nebraska-soc-pressure' not found or deleted`. The file on disk was
correct; the VS Code editor still held an older copy of the notebook after the file changed on
disk. Fixed by *File: Revert File*, restarting the kernel, and running steps 1–3 in order.

**Local run, steps 1–5, all matching the 2026-12-03 Colab run:**
- 93 counties; 41 land-cover and 40 confidence images; no unit warnings
- State mean SOC stock, 0–30 cm: 40.7 Mg C/ha
- Statewide converted at `CONF_MIN = 50`: about 63,818 ha

**Next:** Part 3b. Locally, step 6 pulls the county table straight into `data/`, keeping the
Drive export for Colab and as a fallback. A new step 9 exports the 30 m converted-fields raster
(EPSG:5070, COG) to Drive.
