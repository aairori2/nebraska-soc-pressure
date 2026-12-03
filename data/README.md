# Data

Two county tables produced by the notebook (or the Earth Engine script). The map page (`../index.html`) loads both from this folder.

| File | `CONF_MIN` | Meaning |
|---|---|---|
| `nebraska_soc_conversion.csv` | 50 | Conservative: drops pixels with land-cover confidence below 50 in 2015 or 2024 |
| `nebraska_soc_conversion_conf0.csv` | 0 | Upper bound: keeps every pixel |

## Columns (both files)

| Column | Meaning | Unit |
|---|---|---|
| `GEOID` | County FIPS code (31xxx); joins the CSV to the map | text |
| `NAME` | County name | text |
| `soc_stock_mean` | Mean soil organic carbon stock, 0–30 cm, across the county (SOLUS100, rock-corrected) | Mg C/ha |
| `ha_2016` … `ha_2024` | Grassland or pasture converted to cropland in that year | ha |
| `mg_2016` … `mg_2024` | Soil carbon stock (0–30 cm) on that year's converted land | Mg C |
| `ha_grass` | Converted area that was grassland/herbaceous in 2015 | ha |
| `ha_pasture` | Converted area that was pasture/hay in 2015 | ha |

1 Mg = 1 metric tonne. Totals over several years are the sums of the yearly columns.

## Export log

Note the settings and statewide results each time a file is replaced.

| Date | File | START | END | CONF_END | PRE / POST | CONF_MIN | SOC / BD / FRAG scale | Step 5 area (ha) | County sum (ha) | Carbon (Mg C) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-03 | `nebraska_soc_conversion_conf0.csv` | 2015 | 2025 | 2024 | 3 / 2 | 0 | 1000 / 100 / 1 | 128,728 | 128,736 | 5,952,682 |
| 2026-12-03 | `nebraska_soc_conversion.csv` | 2015 | 2025 | 2024 | 3 / 2 | 50 | 1000 / 100 / 1 | 63,818 | 63,821 | 2,827,602 |

Checks on the 2026-12-03 files: 93 counties in each; `ha_grass + ha_pasture` equals the yearly total; no county has more conversion at `CONF_MIN = 50` than at 0; one county (Sarpy) has none at 50.
