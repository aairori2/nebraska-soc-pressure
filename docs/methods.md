# Method

Version 0.1 adds up two public maps per Nebraska county. Nothing is fitted or predicted: every number is a sum or product of published layers. The notebook (`notebooks/nebraska_soc_conversion.ipynb`) and the Code Editor script (`gee/nebraska_soc_conversion.js`) run the same steps.

## Settings and why

| Setting | Default | Why |
|---|---|---|
| `START` | 2015 | Baseline year; matches the 2015–2025 window of the FAO 2026 assessment |
| `END` | 2024 | Last Annual NLCD year in the Earth Engine community catalog |
| `PRE_YEARS` | 3 | Pixel must be grassland or pasture in each of 2013–2015, so a one-year misclassification cannot start a "conversion" |
| `POST_YEARS` | 2 | Pixel must stay in crops for at least two years through 2024, so a one-year flip is not counted |
| `CONF_MIN` | 50 | Drops pixels with low land-cover confidence (1–100, uncalibrated) in 2015 or 2024; a judgment call, test 0 |
| `SOC_SCALE`, `BD_SCALE` | 1 | SOLUS is documented in % and g/cm³; change only if the unit check shows values 10× or 100× off |

## Step 1. Soil organic carbon stock, 0–30 cm

SOLUS100 predicts soil properties *at* 0, 5, 15 and 30 cm, not for layers. The stock for each layer uses the mean of the carbon densities at its top and bottom (trapezoid rule):

- carbon density at depth *d* = SOC(*d*) (%) × bulk density(*d*) (g/cm³)
- stock of a layer = (density at top + density at bottom) / 2 × thickness (cm)
- stock 0–30 cm = layer 0–5 + layer 5–15 + layer 15–30

Units: 1 % × 1 g/cm³ × 1 cm = 1 Mg C/ha.

**Worked example.** SOC of 2.0, 1.8, 1.4 and 1.0 % with bulk density of 1.25, 1.30, 1.35 and 1.40 g/cm³:

| Layer | Densities at top and bottom | Thickness | Stock |
|---|---|---|---|
| 0–5 cm | 2.50, 2.34 | 5 cm | 12.1 Mg C/ha |
| 5–15 cm | 2.34, 1.89 | 10 cm | 21.2 Mg C/ha |
| 15–30 cm | 1.89, 1.40 | 15 cm | 24.7 Mg C/ha |
| **0–30 cm** | | | **≈ 58 Mg C/ha** |

There is no rock-fragment correction because SOLUS100 has no fragment layer. Most Nebraska soils carry few rock fragments, but stocks will be slightly high where fragments are present.

## Step 2. Grassland and pasture converted to cropland

Annual NLCD classes used: 71 grassland/herbaceous, 81 pasture/hay, 82 cultivated crops. A 30 m pixel counts as converted when all four hold:

1. It was grassland or pasture in every year 2013–2015.
2. It has been in crops without a break from its **conversion year** through 2024. The notebook finds this by counting back from 2024 while the pixel stays in crops.
3. The conversion year is 2023 or earlier (at least two cropped years).
4. Land-cover confidence was at least `CONF_MIN` in both 2015 and 2024.

| Pixel history | Result |
|---|---|
| Grass 2013–2016, crops 2017–2024 | Converted in **2017** |
| Pasture to 2015, crops 2018, pasture 2019, crops 2020–2024 | Converted in **2020**: the unbroken run of crops starts in 2020 |
| Grass to 2023, crops only in 2024 | Not counted: one cropped year could be a mapping error |
| Grass to 2015, crops 2016–2019, grass 2020–2024 | Not counted: it no longer is cropland |

## Step 3. County totals

For each year 2016–2023 two layers are built:

- `ha_YYYY`: hectares converted in that year (pixel area ÷ 10,000)
- `mg_YYYY`: those hectares × the 0–30 cm stock (Mg C)

Two more split the converted area by its 2015 class: `ha_grass` and `ha_pasture`. All are summed within each county at 30 m. `soc_stock_mean` is the county mean stock at 100 m (SOLUS resolution). SOLUS values are taken at each 30 m pixel's location (nearest 100 m cell).

The result is exported as one CSV row per county. See [`../data/README.md`](../data/README.md) for the column dictionary.

## Built-in checks

The notebook prints these before the long export, so problems surface early:

- number of counties (should be 93) and number of Annual NLCD images found
- whether the 2013 and 2024 land-cover images were found
- median surface SOC (expect 0.5–3 %) and bulk density (expect 1.1–1.6 g/cm³) across Nebraska
- statewide mean stock and statewide converted area
- after export: statewide totals, the range of county stocks, and the top 10 counties

## Limits

| Limit | Effect | Planned fix |
|---|---|---|
| SOLUS shows recent soil, not pre-plow soil | Totals are carbon *on* converted land, not carbon released | State "exposed, not lost" everywhere; later versions model the baseline from RaCA |
| Conversion rule needs crops through 2024 | Land plowed then returned to grass, or first cropped in 2024, is missed | Test alternative rules; extend to 2025 when it reaches Earth Engine |
| Confidence cutoff is uncalibrated | Totals depend on the threshold | Report totals at `CONF_MIN` 0 and 50 |
| No uncertainty | County totals have no error range | Version 1: spatially correlated posterior draws (see roadmap) |
| No rock-fragment correction | Slight overestimate where fragments occur | Use a fragment layer if one becomes available |
| Pasture/hay vs grassland confusion | Some "pasture" conversions may be hay rotations | Reported separately as `ha_grass` and `ha_pasture` |
