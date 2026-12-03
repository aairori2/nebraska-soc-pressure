# Method

Version 0.2 adds up two public maps per Nebraska county. Nothing is fitted or predicted: every number is a sum or product of published layers. The notebook (`notebooks/nebraska_soc_conversion.ipynb`) and the Code Editor script (`gee/nebraska_soc_conversion.js`) run the same steps.

## Settings and why

| Setting | Value | Why |
|---|---|---|
| `START` | 2015 | Baseline year; matches the 2015–2025 window of the FAO 2026 assessment |
| `END` | 2025 | Last Annual NLCD land-cover year in the Earth Engine copy (41 images, 1985–2025) |
| `CONF_END` | 2024 | Last Annual NLCD confidence year (40 images); found automatically in the notebook |
| `PRE_YEARS` | 3 | Pixel must be grassland or pasture in each of 2013–2015, so a one-year misclassification cannot start a "conversion" |
| `POST_YEARS` | 2 | Pixel must stay in crops for at least two years through 2025, so a one-year flip is not counted |
| `CONF_MIN` | 50 and 0 | Run twice: 50 drops pixels with low land-cover confidence in 2015 or 2024 (conservative); 0 keeps all (upper bound) |
| `SOC_SCALE` | 1000 | SOLUS stores SOC as % × 1000 (Nebraska median at 0 cm: raw 1121 = 1.12 %) |
| `BD_SCALE` | 100 | SOLUS stores bulk density as g/cm³ × 100 (median raw 153 = 1.53 g/cm³) |
| `FRAG_SCALE` | 1 | SOLUS stores rock fragments in whole percent (median 0, max 14 at 1 km) |

The scales are not documented on the Earth Engine catalog page; they were confirmed from the data on 2026-12-03 and the notebook re-checks them every run (it warns if scaled values fall outside plausible ranges).

## Step 1. Soil organic carbon stock, 0–30 cm

SOLUS100 predicts soil properties *at* 0, 5, 15 and 30 cm, not for layers. The stock for each layer uses the mean of the carbon densities at its top and bottom (trapezoid rule):

- carbon density at depth *d* = SOC(*d*) (%) × fine-earth bulk density(*d*) (g/cm³) × (1 − rock fragments(*d*) / 100)
- stock of a layer = (density at top + density at bottom) / 2 × thickness (cm)
- stock 0–30 cm = layer 0–5 + layer 5–15 + layer 15–30

Units: 1 % × 1 g/cm³ × 1 cm = 1 Mg C/ha. SOLUS bulk density (`dbovendry`) is for the fine earth (< 2 mm), so multiplying by the fine-earth volume fraction (1 − rock fragments) gives the stock per hectare of whole soil.

**Worked example** (no rock). SOC of 2.0, 1.8, 1.4 and 1.0 % with bulk density of 1.25, 1.30, 1.35 and 1.40 g/cm³:

| Layer | Densities at top and bottom | Thickness | Stock |
|---|---|---|---|
| 0–5 cm | 2.50, 2.34 | 5 cm | 12.1 Mg C/ha |
| 5–15 cm | 2.34, 1.89 | 10 cm | 21.2 Mg C/ha |
| 15–30 cm | 1.89, 1.40 | 15 cm | 24.7 Mg C/ha |
| **0–30 cm** | | | **≈ 58 Mg C/ha** |

**Result:** state mean 40.7 Mg C/ha (40.8 without the rock correction; Nebraska soils carry almost no rock).

## Step 2. Grassland and pasture converted to cropland

Annual NLCD classes used: 71 grassland/herbaceous, 81 pasture/hay, 82 cultivated crops. A 30 m pixel counts as converted when all four hold:

1. It was grassland or pasture in every year 2013–2015.
2. It has been in crops without a break from its **conversion year** through 2025. The code finds this by counting back from 2025 while the pixel stays in crops.
3. The conversion year is 2024 or earlier (at least two cropped years).
4. Land-cover confidence was at least `CONF_MIN` in both 2015 and 2024.

| Pixel history | Result |
|---|---|
| Grass 2013–2016, crops 2017–2025 | Converted in **2017** |
| Pasture to 2015, crops 2018, pasture 2019, crops 2020–2025 | Converted in **2020**: the unbroken run of crops starts in 2020 |
| Grass to 2024, crops only in 2025 | Not counted: one cropped year could be a mapping error |
| Grass to 2015, crops 2016–2019, grass 2020–2025 | Not counted: it is no longer cropland |

**Result:** 63,818 ha statewide at `CONF_MIN = 50`; 128,728 ha at `CONF_MIN = 0`.

## Step 3. County totals

For each year 2016–2024 two layers are built:

- `ha_YYYY`: hectares converted in that year (pixel area ÷ 10,000)
- `mg_YYYY`: those hectares × the 0–30 cm stock (Mg C)

Two more split the converted area by its 2015 class: `ha_grass` and `ha_pasture`. All are summed within each county at 30 m. `soc_stock_mean` is the county mean stock at 100 m (SOLUS resolution). SOLUS values are taken at each 30 m pixel's location (nearest 100 m cell).

The result is exported as one CSV row per county, once per confidence setting. County sums total 63,821 and 128,736 ha, within a few hectares of the statewide figures (pixels on county edges are counted slightly differently). See [`../data/README.md`](../data/README.md) for the column dictionary and export log.

## Built-in checks

The notebook prints these before the long export, each with the value to expect:

- number of counties (93), land-cover images (41) and confidence images (40)
- whether 2013, 2015 and 2025 land cover and confidence were found, and which confidence year is used
- scaled median surface SOC (1.12 %) and bulk density (1.53 g/cm³), with warnings outside 0.2–5 % and 0.8–1.9 g/cm³
- rock-fragment median, 99th percentile and maximum, and the detected scale
- statewide mean stock (40.7 Mg C/ha; warning outside 15–90) and statewide converted area
- after export: statewide totals, the range of county stocks, and the top 10 counties

## Limits

| Limit | Effect | Planned fix |
|---|---|---|
| SOLUS shows recent soil, not pre-plow soil | Totals are carbon *on* converted land, not carbon released | State "exposed, not lost" everywhere; later versions model the baseline from RaCA |
| Conversion rule needs crops through 2025 | Land plowed then returned to grass, or first cropped in 2025, is missed | Test alternative rules |
| Confidence scores are uncalibrated | Converted area roughly doubles without the cutoff | Report both ends (done); compare with Lark et al. 2008–2016 maps |
| 2025 confidence not yet published | The confidence check uses 2024 for conversions through 2024 | Switch to 2025 when it reaches Earth Engine |
| No statistical uncertainty | The range reflects one mapping choice, not a confidence interval | Version 1: spatially correlated posterior draws (see roadmap) |
| Pasture/hay vs grassland confusion | Some "pasture" conversions may be hay rotations | Reported separately as `ha_grass` and `ha_pasture` |
