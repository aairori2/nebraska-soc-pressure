# Nebraska's newly plowed grassland, and the soil carbon on it

An interactive county map of Nebraska showing how much grassland and pasture was converted to cropland between 2016 and 2023, and how much soil organic carbon (0–30 cm) sits on that converted land.

**All inputs are public; no university or lab data is used.**

> **What this map does and does not show.** It shows soil carbon *exposed* to conversion, not carbon *lost*. No public dataset measures how Nebraska's soil carbon has changed over time, so the map combines a current soil carbon map with a record of where the plow went.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aairori2/nebraska-soc-pressure/blob/main/notebooks/nebraska_soc_conversion.ipynb)

## Why this project

FAO's *Status of the World's Soil Resources 2026* names erosion as the most severe threat to soils and calls for better soil monitoring through harmonized data. In North America, grassland conversion on the Great Plains is a main route to soil carbon loss. Nebraska sits on the boundary between Corn Belt cropland and Great Plains rangeland, so one state holds the whole transition. See [`docs/context.md`](docs/context.md).

## What the map shows

Open `index.html` (or the GitHub Pages site) and switch between three measures for each of the 93 counties:

| Measure | Meaning | Unit |
|---|---|---|
| Carbon on plowed land | Soil carbon stock (0–30 cm) summed over land converted from 2016 through the selected year | Mg C |
| Area plowed | Grassland or pasture converted to cropland, 2016 through the selected year | ha |
| Soil carbon stock | Mean soil organic carbon stock across the county, 0–30 cm | Mg C/ha |

A year slider and Play button build the conversion up year by year. Hovering over a county shows its values and a small chart of hectares converted each year.

## How it works (no modelling)

1. **Soil carbon stock:** SOLUS100 soil organic carbon (%) × bulk density × depth, integrated over the 0, 5, 15 and 30 cm predictions.
2. **Conversion:** Annual NLCD pixels that were grassland or pasture in 2013–2015 and stayed in cultivated crops for at least two years through 2024.
3. **County totals:** converted hectares per year, and the carbon stock on that land.

Full method with worked examples: [`docs/methods.md`](docs/methods.md). Every input and its source: [`docs/data_sources.md`](docs/data_sources.md).

## Reproduce it

You need a Google account and an Earth Engine–enabled Google Cloud project.

1. Open the notebook in Colab with the badge above, or run [`gee/nebraska_soc_conversion.js`](gee/nebraska_soc_conversion.js) in the Earth Engine Code Editor. Both use the same method.
2. Set your Cloud project ID, then run the cells in order. Read the unit checks in step 3 before exporting.
3. The export saves `nebraska_soc_conversion.csv` to Google Drive (`MyDrive/nebraska_soc`).
4. Copy it to [`data/nebraska_soc_conversion.csv`](data/) in this repository. The map page loads it automatically.

To preview the map locally, run `python -m http.server` in the repository folder and open http://localhost:8000. (Opening `index.html` directly from disk blocks the data file; you can still drop the CSV onto the page.)

## Repository layout

```
nebraska-soc-pressure/
├── index.html                      interactive map (served by GitHub Pages)
├── data/
│   ├── README.md                   column dictionary for the exported CSV
│   └── nebraska_soc_conversion.csv added after you run the export
├── notebooks/
│   └── nebraska_soc_conversion.ipynb   Colab notebook (Python Earth Engine API)
├── gee/
│   └── nebraska_soc_conversion.js  same method for the Earth Engine Code Editor
├── docs/
│   ├── context.md                  FAO 2026 report and why Nebraska
│   ├── methods.md                  step-by-step method, worked examples, limits
│   ├── data_sources.md             every dataset, publisher, ID, licence
│   └── roadmap.md                  where the project goes next
├── CHANGELOG.md                    versions and corrections of record
└── LICENSE
```

## Limits

- **Exposed, not lost.** SOLUS reflects recent conditions, not the soil before plowing.
- **Missed conversions:** land plowed and returned to grass before 2024 is not counted, nor is land first cropped in 2024.
- **Land-cover confidence cutoff (50)** is a judgment call; the scores are uncalibrated.
- **No uncertainty range yet,** and no rock-fragment correction (SOLUS100 has no fragment layer).
- **Years:** the Earth Engine copy of Annual NLCD currently ends in 2024; USGS has released 2025.

## Roadmap

This is version 0.1, a simple overlay. Later versions add a validated soil carbon model with uncertainty, following the five-check framework from my soil nitrogen work. See [`docs/roadmap.md`](docs/roadmap.md).

## Data credits

USDA-NRCS (SOLUS100), U.S. Geological Survey (Annual NLCD), Awesome GEE Community Catalog (Earth Engine copy of Annual NLCD), U.S. Census Bureau (TIGER county boundaries). Full citations in [`docs/data_sources.md`](docs/data_sources.md).

## Author

Aldi Airori, soil scientist, Lincoln, Nebraska.

## Licence

Code: MIT (see [`LICENSE`](LICENSE)). Input data remain under their publishers' terms.
