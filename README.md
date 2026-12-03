# Nebraska's newly plowed grassland, and the soil carbon on it

**How much grassland did Nebraska plow up between 2016 and 2024, and how much soil carbon sits on that land?** An interactive county map built entirely from public data (SOLUS100 soil carbon × Annual NLCD land cover) in Google Earth Engine.

[![Live map](https://img.shields.io/badge/live%20map-GitHub%20Pages-2e7d32)](https://aairori2.github.io/nebraska-soc-pressure/)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/aairori2/nebraska-soc-pressure/blob/main/notebooks/nebraska_soc_conversion.ipynb)
[![Version](https://img.shields.io/badge/version-0.2.0-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)
[![Earth Engine](https://img.shields.io/badge/Google-Earth%20Engine-4285F4)](https://earthengine.google.com/)

**Live map:** https://aairori2.github.io/nebraska-soc-pressure/

All inputs are public; no university or lab data is used.

> **What this map does and does not show.** It shows soil carbon *exposed* to conversion, not carbon *lost*. No public dataset measures how Nebraska's soil carbon has changed over time, so the map combines a current soil carbon map with a record of where the plow went.

## Contents

[Results](#results-v020-exported-2026-12-03) · [Why this project](#why-this-project) · [What the map shows](#what-the-map-shows) · [How it works](#how-it-works-no-modelling) · [Reproduce it](#reproduce-it) · [Repository layout](#repository-layout) · [Limits](#limits) · [Roadmap](#roadmap) · [Cite](#how-to-cite)

## Results (v0.2.0, exported 2026-12-03)

Every figure is a range. The conservative end drops pixels with low land-cover confidence (below 50 in 2015 or 2024); the upper end keeps them.

| Statewide, 2016–2024 | Conservative | Upper bound |
|---|---|---|
| Grassland and pasture converted to cropland | 63,821 ha (157,700 acres) | 128,736 ha (318,100 acres) |
| Soil carbon (0–30 cm) on that land | 2.83 million Mg C | 5.95 million Mg C |
| Mean stock on converted land | 44.3 Mg C/ha | 46.2 Mg C/ha |
| Share that was grassland (not pasture/hay) in 2015 | 97% | 93% |

For comparison, the state mean stock is 40.7 Mg C/ha: converted land holds somewhat more carbon than the average acre.

**Counties with the most carbon on converted land** (conservative): Boone, Gage, Pawnee, Webster, Kimball. With no cutoff the order shifts (Gage, Pawnee, Boone, Cedar, Knox), so treat county rankings as approximate.

**The confidence cutoff matters.** Removing it roughly doubles the converted area (county ratios 0.37–0.60 in the middle half). Change happens at field edges and in mixed pixels, where grassland, pasture and crops are hardest to tell apart.

## Why this project

FAO's *Status of the World's Soil Resources 2026* names erosion as the most severe threat to soils and calls for better soil monitoring through harmonized data. In North America, grassland conversion on the Great Plains is a main route to soil carbon loss. Nebraska sits on the boundary between Corn Belt cropland and Great Plains rangeland, so one state holds the whole transition. See [`docs/context.md`](docs/context.md).

## What the map shows

Open the [live map](https://aairori2.github.io/nebraska-soc-pressure/), or `index.html` locally. For each of the 93 counties:

| Measure | Meaning | Unit |
|---|---|---|
| Carbon on plowed land | Soil carbon stock (0–30 cm) summed over land converted from 2016 through the selected year | Mg C |
| Area plowed | Grassland or pasture converted to cropland, 2016 through the selected year | ha |
| Soil carbon stock | Mean soil organic carbon stock across the county, 0–30 cm | Mg C/ha |

A toggle switches between the conservative and upper-bound layers; tooltips and the county table show both. A year slider and Play button build the conversion up year by year.

## How it works (no modelling)

1. **Soil carbon stock:** SOLUS100 soil organic carbon (%) × fine-earth bulk density × (1 − rock fragments) × depth, integrated over the 0, 5, 15 and 30 cm predictions.
2. **Conversion:** Annual NLCD pixels that were grassland or pasture in 2013–2015 and stayed in cultivated crops for at least two years through 2025.
3. **County totals:** converted hectares per year, and the carbon stock on that land, for two confidence settings.

Full method with worked examples: [`docs/methods.md`](docs/methods.md). Every input and its source: [`docs/data_sources.md`](docs/data_sources.md).

## Reproduce it

You need a Google account and an Earth Engine–enabled Google Cloud project registered for noncommercial use (the free Community tier is enough).

1. Open the notebook in Colab with the badge above, or run [`gee/nebraska_soc_conversion.js`](gee/nebraska_soc_conversion.js) in the Earth Engine Code Editor. Both use the same method.
2. Set your Cloud project ID and run the cells in order. Each check cell lists the output to expect.
3. Export twice: `CONF_MIN = 50` as `nebraska_soc_conversion`, and `CONF_MIN = 0` as `nebraska_soc_conversion_conf0`. Files land in Google Drive (`MyDrive/nebraska_soc`).
4. Put both CSVs in [`data/`](data/). The map page loads them automatically.

To preview the map locally, run `python -m http.server` in the repository folder and open http://localhost:8000. (Opening `index.html` directly from disk blocks the data files; you can still drop the CSVs onto the page.)

## Repository layout

```
nebraska-soc-pressure/
├── index.html                      interactive map (served by GitHub Pages)
├── data/
│   ├── README.md                   column dictionary and export log
│   ├── nebraska_soc_conversion.csv         conservative (confidence ≥ 50)
│   └── nebraska_soc_conversion_conf0.csv   upper bound (no cutoff)
├── notebooks/
│   └── nebraska_soc_conversion.ipynb   Colab notebook (Python Earth Engine API)
├── gee/
│   └── nebraska_soc_conversion.js  same method for the Earth Engine Code Editor
├── docs/
│   ├── context.md                  FAO 2026 report and why Nebraska
│   ├── methods.md                  step-by-step method, worked examples, limits
│   ├── data_sources.md             every dataset, publisher, ID, storage scale
│   └── roadmap.md                  where the project goes next
├── CHANGELOG.md                    versions and corrections of record
├── CITATION.cff                    how to cite this repository
└── LICENSE
```

## Limits

- **Exposed, not lost.** SOLUS reflects recent conditions, not the soil before plowing.
- **Missed conversions:** land plowed and returned to grass before 2025 is not counted, nor is land first cropped in 2025.
- **Confidence:** scores are uncalibrated, and the 2025 confidence layer is not yet available, so the check uses 2015 and 2024. This is why results are given as a range.
- **No statistical uncertainty yet:** the range reflects one mapping choice, not a confidence interval.

## Roadmap

Version 0.2 is a simple overlay with real data. Later versions add a validated soil carbon model with uncertainty, following the five-check framework from my soil nitrogen work. See [`docs/roadmap.md`](docs/roadmap.md).

## Data credits

USDA-NRCS (SOLUS100), U.S. Geological Survey (Annual NLCD), Awesome GEE Community Catalog (Earth Engine copy of Annual NLCD), U.S. Census Bureau (TIGER county boundaries). Full citations in [`docs/data_sources.md`](docs/data_sources.md).

## Author

Aldi Airori, soil scientist, Lincoln, Nebraska.

## How to cite

Use GitHub's **Cite this repository** button (from [`CITATION.cff`](CITATION.cff)), or:

> Airori, A. (2026). *Nebraska's newly plowed grassland, and the soil carbon on it* (v0.2.0) [Software and data]. https://github.com/aairori2/nebraska-soc-pressure

## Licence

Code: MIT (see [`LICENSE`](LICENSE)). Input data remain under their publishers' terms.
