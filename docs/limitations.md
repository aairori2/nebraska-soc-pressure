# Limitations

This is a **preliminary proof of concept**. It estimates how much soil organic carbon (SOC, 0–30 cm) sat on Nebraska land mapped as grassland or pasture in 2013–2015 that was mapped as cropland from 2016–2024. The figures are carbon **exposed to conversion**, not carbon lost or emitted. They are reported as a range, because the analysis cannot yet say where in that range the true value lies. A more rigorous, peer-reviewed study is being developed separately.

## 1. Conversion is inferred from land-cover maps

Nobody observed tillage or broken sod. "Converted" means the USGS Annual NLCD land-cover product changed a pixel from grassland (class 71) or pasture/hay (81) to cultivated crops (82) and kept it there.

Annual NLCD is weakest at exactly this kind of change. Its developers report a 16-class overall accuracy of 64.7 ± 0.5% and describe change-detection accuracy as low (Jin et al., 2026).

## 2. Why the result is a range

The **upper bound** (128,736 ha; 5.95 Tg C) counts every pixel that meets the rule. The **conservative** figure (63,821 ha; 2.83 Tg C) keeps only pixels where Annual NLCD's own per-pixel confidence was at least 50 in both 2015 and 2024.

That confidence layer has no published accuracy assessment, so the 50 cutoff is a judgment call. The gap between the two numbers is a measure of uncertainty, not a confidence interval.

## 3. Hay, alfalfa and fallow can look like conversion

Hay and alfalfa stands, and fallow or idle fields, are often rotated with row crops. Studies based on land-cover maps can count that rotation as grassland loss (Kline et al., 2013). Pixels that start as pasture/hay (class 81) are the most exposed to this error. They are 3–7% of the converted area here.

## 4. "Grassland" is not all native prairie

The grassland class includes Conservation Reserve Program (CRP) land and other fields that were cropped before. Earlier work in the region could not separate native sod from CRP, hay or pasture (Wright & Wimberly, 2013).

Nationally, nearly 80% of land leaving CRP in 2013–2016 went into crop production (Bigelow et al., 2020). Previously cropped land holds less carbon than never-plowed prairie, so its share of the carbon total is likely overstated.

## 5. Gross conversion only: no reversion

The analysis counts land going from grass to crops. It does not count cropland going back to grass.

In Nebraska in 2006–2011, about 125,000 ha went from grass to corn/soy, while about 100,000 ha went the other way, for a net loss of about 25,000 ha (Wright & Wimberly, 2013). The net change in 2016–2024 is likely much smaller than the gross figures shown here.

## 6. Year-by-year numbers are not a trend

A pixel must stay cropland every year through 2025 to count. Land converted in 2016 has to pass ten straight years, while land converted in 2024 needs only two. A single misclassified year removes a pixel, so early years are likely undercounted relative to late years.

Read the per-year figures as "detected conversion year", not as a trend.

## 7. No minimum patch size

Single 30 m pixels are counted. Isolated pixels are more likely to be classification noise than real fields. Comparable studies removed patches smaller than about 2 ha (5 acres; Lark et al., 2020).

## 8. Soil carbon comes from a model, not measurements

SOC, bulk density and rock fragments come from USDA-NRCS SOLUS100. These are machine-learning predictions on a 100 m grid (Nauman et al., 2024), resampled here to 30 m by nearest neighbour.

- SOLUS publishes lower and upper prediction limits, but this proof of concept does not propagate them. The carbon totals carry soil-map uncertainty that is not shown.
- The storage scale factors were confirmed from the data's value ranges, not yet from the official metadata.
- The predictions do not refer to a single date, so they may not represent soil just before conversion.

## 9. Exposed is not lost

How much of the exposed carbon is eventually lost depends on management and time. Nebraska paired sites show about 29% less SOC under long-term arable land than under native prairie in the top 50 cm (Anuo et al.). A temperate meta-analysis gives 36 ± 5% at about 30 cm over roughly 17 years (Poeplau et al., 2011).

These rates are context only and are not applied to the results.

## 10. Topsoil only

Only 0–30 cm is counted. In Nebraska prairie soils, a large share of SOC sits below 50 cm (57–67% at the sites in Anuo et al.), but conversion affects deeper carbon much less.

## 11. The spot check is not an accuracy assessment

A 50-point visual check against NAIP aerial imagery and the USDA Cropland Data Layer (25 points per stratum, see below) estimates how many mapped conversions look real. It measures false positives only, not missed conversions. It has wide confidence intervals and usually a single interpreter. A formal, stratified accuracy assessment (Olofsson et al., 2014) is planned for the full study.

**Spot-check result:** _in progress; the result will be added here when labelling is finished._

## References

- Anuo, C. O., et al. Storage and persistence of organic carbon in the upper three meters of soil under arable and native prairie land use. *Plant and Soil*.
- Bigelow, D., et al. (2020). *The Fate of Land in Expiring Conservation Reserve Program Contracts, 2013–16*. USDA ERS EIB-215.
- Jin, S., et al. (2026). Annual National Land Cover Database Collection 1.0. *Remote Sensing of Environment*. https://doi.org/10.1016/j.rse.2026.115753
- Kline, K. L., Singh, N., & Dale, V. H. (2013). Cultivated hay and fallow/idle cropland confound analysis of grassland conversion in the Western Corn Belt. *PNAS*, 110, E2863. https://doi.org/10.1073/pnas.1306646110
- Lark, T. J., Spawn, S. A., Bougie, M., & Gibbs, H. K. (2020). Cropland expansion in the United States produces marginal yields at high costs to wildlife. *Nature Communications*, 11, 4295. https://doi.org/10.1038/s41467-020-18045-z
- Nauman, T. W., et al. (2024). Soil landscapes of the United States (SOLUS). *Soil Science Society of America Journal*, 88(6), 2046–2065. https://doi.org/10.1002/saj2.20769
- Olofsson, P., et al. (2014). Good practices for estimating area and assessing accuracy of land change. *Remote Sensing of Environment*, 148, 42–57. https://doi.org/10.1016/j.rse.2014.02.015
- Poeplau, C., et al. (2011). Temporal dynamics of soil organic carbon after land-use change in the temperate zone. *Global Change Biology*, 17, 2415–2427. https://doi.org/10.1111/j.1365-2486.2011.02408.x
- Wright, C. K., & Wimberly, M. C. (2013). Recent land use change in the Western Corn Belt threatens grasslands and wetlands. *PNAS*, 110, 4134–4139. https://doi.org/10.1073/pnas.1215404110
