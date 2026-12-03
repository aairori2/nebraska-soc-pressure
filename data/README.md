# Data

`nebraska_soc_conversion.csv` is produced by the notebook or the Earth Engine script and committed here. The map page (`../index.html`) loads it from this path.

It is not in the repository until the export has been run.

## Columns

| Column | Meaning | Unit |
|---|---|---|
| `GEOID` | County FIPS code (31xxx); joins the CSV to the map | text |
| `NAME` | County name | text |
| `soc_stock_mean` | Mean soil organic carbon stock, 0–30 cm, across the county (SOLUS100) | Mg C/ha |
| `ha_2016` … `ha_2023` | Grassland or pasture converted to cropland in that year | ha |
| `mg_2016` … `mg_2023` | Soil carbon stock (0–30 cm) on that year's converted land | Mg C |
| `ha_grass` | Converted area that was grassland/herbaceous in 2015 | ha |
| `ha_pasture` | Converted area that was pasture/hay in 2015 | ha |

1 Mg = 1 metric tonne. Totals over several years are the sums of the yearly columns.

## Record of each export

Note the settings used each time the file is replaced:

| Date | START | END | PRE_YEARS | POST_YEARS | CONF_MIN | SOC_SCALE | BD_SCALE | Notes |
|---|---|---|---|---|---|---|---|---|
| | 2015 | 2024 | 3 | 2 | 50 | | | first export |
