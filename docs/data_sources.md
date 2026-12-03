# Data sources

Every input is public and read directly in Google Earth Engine; nothing is downloaded by hand.

| Dataset | Publisher | Used for | Resolution / years | Earth Engine ID |
|---|---|---|---|---|
| SOLUS100 soil organic carbon | USDA-NRCS | SOC at 0, 5, 15, 30 cm | 100 m | image `soc` in `USDA/SOLUS100/V0` |
| SOLUS100 bulk density | USDA-NRCS | Oven-dry fine-earth bulk density | 100 m | image `dbovendry` in `USDA/SOLUS100/V0` |
| SOLUS100 rock fragments | USDA-NRCS | Rock-fragment volume (%) | 100 m | image `fragvol` in `USDA/SOLUS100/V0` |
| Annual NLCD land cover | U.S. Geological Survey | Yearly land-cover class, 2013–2025 | 30 m, annual | `projects/sat-io/open-datasets/USGS/ANNUAL_NLCD/LANDCOVER` |
| Annual NLCD land cover confidence | U.S. Geological Survey | Confidence filter (1–100, uncalibrated), 2015 and 2024 | 30 m, annual | `projects/sat-io/open-datasets/USGS/ANNUAL_NLCD/LANDCOVER_CONFIDENCE` |
| TIGER county boundaries | U.S. Census Bureau | Nebraska counties (state code 31) | 2018 vintage | `TIGER/2018/Counties` |
| County outlines in `index.html` | U.S. Census Bureau, via plotly/datasets | Drawing the map (simplified) | Generalized | Embedded in the page |

## Notes on each source

**SOLUS100.** The collection holds 19 images: `anylithicdpt`, `caco3`, `cec7`, `claytotal`, `dbovendry`, `ec`, `ecec`, `fragvol`, `gypsum`, `ph1to1h2o`, `sandco`, `sandfine`, `sandmed`, `sandtotal`, `sandvc`, `sandvf`, `sar`, `silttotal`, `soc`. Each depth has four bands: `r_{depth}_cm_p` (predicted value, used here), `_l` and `_h` (lower and upper 95% limits) and `_rpi` (relative prediction interval).

Two things the Earth Engine catalog page does not say, found by inspecting the data:
- Bulk density is the image `dbovendry`. The page lists it as `bd`, which does not exist.
- Values are stored as scaled integers: SOC = % × 1000, bulk density = g/cm³ × 100, rock fragments = whole %.

Links:
- Catalog page: https://developers.google.com/earth-engine/datasets/catalog/USDA_SOLUS100_V0
- Product page: https://www.nrcs.usda.gov/resources/data-and-reports/soil-landscapes-of-the-united-states-solus
- Citation: Nauman, T. W., et al. (2024). Soil Science Society of America Journal, 88(6).

**Annual NLCD.** USGS's yearly land-cover record (Collection 1.2 covers 1985–2025). The Earth Engine copy used here is maintained by the Awesome GEE Community Catalog (sat-io), not Google's official catalog. As of 2026-12-03 it holds land cover for 1985–2025 (41 images) and confidence for 1985–2024 (40 images); the catalog page itself still lists 1985–2024. Images carry dates, so years are selected with `filterDate`. Classes used: 71 grassland/herbaceous, 81 pasture/hay, 82 cultivated crops.
- USGS release: https://www.usgs.gov/centers/eros/news/annual-nlcd-collection-12-now-available
- Community catalog page: https://gee-community-catalog.org/projects/annual_nlcd/
- Class legend: https://www.mrlc.gov/node/661
- Citation: U.S. Geological Survey (2024). Annual NLCD Collection 1 Science Products. https://doi.org/10.5066/P94UXNTS

**TIGER counties.** Census county boundaries, filtered to `STATEFP = '31'`. The `GEOID` (five-digit FIPS code) joins the exported CSVs to the map.

**Map outlines.** `index.html` embeds simplified Nebraska county outlines from the plotly/datasets county GeoJSON (Census cartographic boundaries), rounded to about 100 m for a small page.
- https://github.com/plotly/datasets/blob/master/geojson-counties-fips.json

## Context sources (not model inputs)

- FAO (2026). Status of the World's Soil Resources 2026: https://www.fao.org/global-soil-partnership/resources/news/details/fao-at-cop17--new-report-warns-soil-degradation-worsening-as-adoption-of-proven-solutions-lags/en
- Spawn, S. A., Lark, T. J., & Gibbs, H. K. (2019). Carbon emissions from cropland expansion in the United States. Environmental Research Letters 14, 045009. https://doi.org/10.1088/1748-9326/ab0399
- Lark, T. J., Spawn, S. A., Bougie, M., & Gibbs, H. K. (2020). Cropland expansion in the United States produces marginal yields at high costs to wildlife. Nature Communications 11, 4295. https://pmc.ncbi.nlm.nih.gov/articles/PMC7481238
