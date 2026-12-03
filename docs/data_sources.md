# Data sources

Every input is public and read directly in Google Earth Engine; nothing is downloaded by hand.

| Dataset | Publisher | Used for | Resolution / years | Earth Engine ID |
|---|---|---|---|---|
| SOLUS100 soil properties | USDA-NRCS | Soil organic carbon (%) and bulk density (g/cm³) at 0, 5, 15, 30 cm | 100 m | `USDA/SOLUS100/V0/soc`, `USDA/SOLUS100/V0/bd` |
| Annual NLCD land cover | U.S. Geological Survey | Yearly land-cover class, 2013–2024 | 30 m, annual | `projects/sat-io/open-datasets/USGS/ANNUAL_NLCD/LANDCOVER` |
| Annual NLCD land cover confidence | U.S. Geological Survey | Confidence filter (1–100, uncalibrated) | 30 m, annual | `projects/sat-io/open-datasets/USGS/ANNUAL_NLCD/LANDCOVER_CONFIDENCE` |
| TIGER county boundaries | U.S. Census Bureau | Nebraska counties (state code 31) | 2018 vintage | `TIGER/2018/Counties` |
| County outlines in `index.html` | U.S. Census Bureau, via plotly/datasets | Drawing the map (simplified) | Generalized | Embedded in the page |

## Notes on each source

**SOLUS100.** Each depth has four bands: `r_{depth}_cm_p` (predicted value, used here), `_l` and `_h` (lower and upper 95% limits) and `_rpi` (relative prediction interval). The 95% limits are not yet used; they are a candidate input for an uncertainty range. Earth Engine's catalog example displays SOC with a maximum of 2000, which is why the notebook checks units before computing stocks.
- Catalog page: https://developers.google.com/earth-engine/datasets/catalog/USDA_SOLUS100_V0
- Product page: https://www.nrcs.usda.gov/resources/data-and-reports/soil-landscapes-of-the-united-states-solus
- Citation: Nauman, T. W., et al. (2024). Soil Science Society of America Journal, 88(6).

**Annual NLCD.** USGS's yearly land-cover record. The official release (Collection 1.2) covers 1985–2025, but the Earth Engine copy used here is maintained by the Awesome GEE Community Catalog (sat-io), not Google's official catalog, and lists 1985–2024. Classes used: 71 grassland/herbaceous, 81 pasture/hay, 82 cultivated crops.
- USGS release: https://www.usgs.gov/centers/eros/news/annual-nlcd-collection-12-now-available
- Community catalog page: https://gee-community-catalog.org/projects/annual_nlcd/
- Class legend: https://www.mrlc.gov/node/661
- Citation: U.S. Geological Survey (2024). Annual NLCD Collection 1 Science Products. https://doi.org/10.5066/P94UXNTS

**TIGER counties.** Census county boundaries, filtered to `STATEFP = '31'`. The `GEOID` (five-digit FIPS code) joins the exported CSV to the map.

**Map outlines.** `index.html` embeds simplified Nebraska county outlines from the plotly/datasets county GeoJSON (Census cartographic boundaries), rounded to about 100 m for a small page.
- https://github.com/plotly/datasets/blob/master/geojson-counties-fips.json

## Context sources (not model inputs)

- FAO (2026). Status of the World's Soil Resources 2026: https://www.fao.org/global-soil-partnership/resources/news/details/fao-at-cop17--new-report-warns-soil-degradation-worsening-as-adoption-of-proven-solutions-lags/en
- Spawn, S. A., Lark, T. J., & Gibbs, H. K. (2019). Carbon emissions from cropland expansion in the United States. Environmental Research Letters 14, 045009. https://doi.org/10.1088/1748-9326/ab0399
- Lark, T. J., Spawn, S. A., Bougie, M., & Gibbs, H. K. (2020). Cropland expansion in the United States produces marginal yields at high costs to wildlife. Nature Communications 11, 4295. https://pmc.ncbi.nlm.nih.gov/articles/PMC7481238
