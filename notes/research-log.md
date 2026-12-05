# Research log

Running record of what was done and found in this project, newest first.

## 2026-12-05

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
