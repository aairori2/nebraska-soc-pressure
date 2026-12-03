# Changelog

## v0.1.0 — 2026-12-03

### Added
- Earth Engine Code Editor script (`gee/nebraska_soc_conversion.js`) and Colab notebook (`notebooks/nebraska_soc_conversion.ipynb`): SOLUS100 soil carbon stock, 0–30 cm, and Annual NLCD grassland/pasture-to-cropland conversion, totalled per Nebraska county.
- Interactive county map (`index.html`) with three measures, a year slider, county table and CSV loader.
- Documentation: method, data sources, context, roadmap.

### Corrections of record (made during planning, before any results)
- RaCA soil carbon values were first described as "measured". Most are VNIR-spectroscopy predictions; only each site's central pedon was lab-analysed at KSSL.
- RaCA sampling was first given as 2010–2011. Confirmed only that the project began in 2010 and sampled in the early 2010s.
- The Cropland Data Layer was first listed as 30 m for 2008–2025. It is 30 m through 2023 and 10 m from 2024.
- An Iowa erosion comparison from the regional summary (4.7 vs 12.6 t/ha/yr) could not be traced to a published source and was dropped.
- The project was first framed as mapping "carbon changes". No public dataset measures soil carbon change in Nebraska, so it maps carbon exposed to conversion.
- Annual NLCD 2025 (Collection 1.2) is released by USGS but not yet in the Earth Engine community catalog; this version stops at 2024.
