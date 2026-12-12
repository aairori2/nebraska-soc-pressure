"""Draw the 50-point spot-check sample from the 30 m converted-fields raster.

Strata (from the field_code raster made in notebook step 9):
  - "conservative": codes 11-19 (converted AND confidence >= 50 in 2015 and 2024)
  - "upper_only":   codes 1-9   (converted, but only counted when the confidence filter is off)
Conversion year = 2015 + (code % 10).

Outputs (in data/spotcheck/):
  spotcheck_points.csv        id, lon, lat, stratum, code, conv_year  (keep closed while labelling)
  spotcheck_labels_blind.csv  id, lon, lat + empty label columns       (fill this in)
  spotcheck_points.js         JavaScript array to paste into gee/spotcheck_viewer.js

Usage (from the repo root, .venv active):
  python scripts/spotcheck_sample.py                       # finds raw/nebraska_converted_fields_30m*.tif
  python scripts/spotcheck_sample.py --raster path/to.tif --n-per-stratum 25 --seed 2026
"""

import argparse
import csv
import glob
import json
from pathlib import Path

import numpy as np
import rasterio
from rasterio.merge import merge
from pyproj import Transformer

STRATA = {"conservative": range(11, 20), "upper_only": range(1, 10)}
LABEL_COLUMNS = [
    "grass_before",    # y / n / unsure : grass or pasture in the imagery before conv_year?
    "crop_after",      # y / n / unsure : row crop (rows, pivot, bare tilled soil) after conv_year?
    "looks_like",      # converted / hay_or_alfalfa / crp_or_grass / already_crop / other
    "confidence",      # 1 low, 2 medium, 3 high
    "interpreter",
    "notes",
]


def read_raster(paths):
    """Read one GeoTIFF, or mosaic several export tiles, into (array, transform, crs)."""
    if len(paths) == 1:
        with rasterio.open(paths[0]) as src:
            return src.read(1), src.transform, src.crs
    sources = [rasterio.open(p) for p in paths]
    try:
        arr, transform = merge(sources, nodata=0)
        return arr[0], transform, sources[0].crs
    finally:
        for s in sources:
            s.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raster", nargs="*", help="GeoTIFF(s); default raw/nebraska_converted_fields_30m*.tif")
    ap.add_argument("--n-per-stratum", type=int, default=25)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="data/spotcheck")
    args = ap.parse_args()

    paths = args.raster or sorted(glob.glob("raw/nebraska_converted_fields_30m*.tif"))
    if not paths:
        raise SystemExit("No raster found. Put the step 9 GeoTIFF in raw/ or pass --raster.")
    arr, transform, crs = read_raster(paths)
    print(f"Raster: {paths} | shape {arr.shape} | CRS {crs}")

    rng = np.random.default_rng(args.seed)
    to_wgs84 = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    flat = arr.ravel()
    rows_out = []
    for stratum, codes in STRATA.items():
        idx = np.flatnonzero(np.isin(flat, list(codes)))
        print(f"{stratum}: {idx.size:,} pixels (~{idx.size * 0.09:,.0f} ha)")
        if idx.size < args.n_per_stratum:
            raise SystemExit(f"Only {idx.size} pixels in {stratum}; lower --n-per-stratum.")
        pick = rng.choice(idx, size=args.n_per_stratum, replace=False)
        r, c = np.unravel_index(pick, arr.shape)
        xs, ys = rasterio.transform.xy(transform, r, c, offset="center")
        lons, lats = to_wgs84.transform(np.asarray(xs), np.asarray(ys))
        for lon, lat, code in zip(lons, lats, flat[pick]):
            code = int(code)
            rows_out.append({"stratum": stratum, "code": code, "conv_year": 2015 + code % 10,
                             "lon": round(float(lon), 6), "lat": round(float(lat), 6)})

    # Shuffle so the labeller cannot tell the strata apart by id order.
    order = rng.permutation(len(rows_out))
    rows_out = [rows_out[i] for i in order]
    for i, row in enumerate(rows_out, start=1):
        row["id"] = i

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "spotcheck_points.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "lon", "lat", "stratum", "code", "conv_year"])
        w.writeheader()
        w.writerows(rows_out)
    with open(out / "spotcheck_labels_blind.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "lon", "lat"] + LABEL_COLUMNS)
        w.writeheader()
        for row in rows_out:
            w.writerow({"id": row["id"], "lon": row["lon"], "lat": row["lat"]})
    js_pts = [{"id": r["id"], "lon": r["lon"], "lat": r["lat"]} for r in rows_out]
    (out / "spotcheck_points.js").write_text("var pts = " + json.dumps(js_pts) + ";\n")
    (out / "spotcheck_meta.json").write_text(json.dumps(
        {"raster": paths, "seed": args.seed, "n_per_stratum": args.n_per_stratum,
         "strata": {k: [min(v), max(v)] for k, v in STRATA.items()}}, indent=2))
    print(f"Wrote {len(rows_out)} points to {out}/ (seed {args.seed})")


if __name__ == "__main__":
    main()
