# Roadmap

## v0.1–0.2 — Simple overlay (done)

- [x] Earth Engine script and Colab notebook: SOLUS stock × Annual NLCD conversion, per county
- [x] Interactive county map with year slider
- [x] Documentation: method, data sources, context
- [x] Run the export and commit the county CSVs
- [x] Report totals at confidence cutoff 0 and 50 (map toggle and README table)
- [x] Rock-fragment correction
- [x] Extend land cover to 2025
- [ ] Turn on GitHub Pages and add a map screenshot to the README

## v0.3 — Robustness

- [ ] Switch the confidence check to 2025 when it reaches Earth Engine
- [ ] Compare the conversion rule with Lark et al.'s 2008–2016 maps (pixel agreement, county totals)
- [ ] Check state totals against WWF Plowprint where Nebraska figures are reported
- [ ] Label the crop that replaced each converted pixel (Cropland Data Layer)
- [ ] Use SOLUS 95% limits to show how stock uncertainty affects county totals

## v1.0 — Validated soil carbon model

Applies the five checks from my soil nitrogen data fusion framework, moved from time to space:

1. Coverage audit of public RaCA soil carbon sites in Nebraska (count sites, not samples)
2. Covariates matched to RaCA's location uncertainty; no raw coordinates as covariates
3. Covariate ranking inside each training fold, reported three ways
4. Gaussian process regression validated by spatial block and site-grouped folds, scored against simple baselines and SOLUS100; coverage at 50/80/95% with width and an interval score
5. County totals with spatially correlated posterior draws

The modelling code will be written as part of my own Bayesian practice.
