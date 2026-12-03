# Changelog

## v0.2.0 — 2026-12-03

First real data.

### Added
- `data/nebraska_soc_conversion.csv` (confidence ≥ 50) and `data/nebraska_soc_conversion_conf0.csv` (no cutoff), with an export log in `data/README.md`.
- Map: toggle between the conservative and upper-bound layers; both values in tooltips, the statewide total and the county table; loads both CSVs; always opens on the conservative layer.
- Rock-fragment correction from SOLUS `fragvol` (state mean stock 40.8 → 40.7 Mg C/ha).
- Expected outputs written into every check cell of the notebook; range checks that warn on implausible scaled values.
- Results section in the README.

### Changed
- Window extended: land cover through 2025, conversions 2016–2024 (was through 2024 and 2016–2023).
- Confidence filter uses 2015 and the latest confidence year found (2024), because 2025 confidence is not yet published.

### Corrections of record
- Bulk density was read from `USDA/SOLUS100/V0/bd`, as the Earth Engine catalog page lists it. That image does not exist; the bulk-density image is `dbovendry`. Images are now looked up by name in the collection.
- SOLUS values were assumed to be stored in natural units (scale 1). They are scaled integers: SOC = % × 1000, bulk density = g/cm³ × 100. Caught by the unit check before any export.
- Rock fragments were listed as unavailable in SOLUS100. The collection has `fragvol`.
- The Annual NLCD copy in Earth Engine was described as ending in 2024. Land cover runs to 2025; only confidence ends in 2024.

## v0.1.0 — 2026-12-03

### Added
- Earth Engine Code Editor script and Colab notebook: SOLUS100 soil carbon stock, 0–30 cm, and Annual NLCD grassland/pasture-to-cropland conversion, totalled per Nebraska county.
- Interactive county map (`index.html`) with three measures, a year slider, county table and CSV loader.
- Documentation: method, data sources, context, roadmap.

### Corrections of record (made during planning, before any results)
- RaCA soil carbon values were first described as "measured". Most are VNIR-spectroscopy predictions; only each site's central pedon was lab-analysed at KSSL.
- RaCA sampling was first given as 2010–2011. Confirmed only that the project began in 2010 and sampled in the early 2010s.
- The Cropland Data Layer was first listed as 30 m for 2008–2025. It is 30 m through 2023 and 10 m from 2024.
- An Iowa erosion comparison from the regional summary (4.7 vs 12.6 t/ha/yr) could not be traced to a published source and was dropped.
- The project was first framed as mapping "carbon changes". No public dataset measures soil carbon change in Nebraska, so it maps carbon exposed to conversion.
