"""Summarize the spot check: share of sampled pixels that look like real grassland-to-crop conversion.

Joins data/spotcheck/spotcheck_labels_blind.csv (your labels) with spotcheck_points.csv (strata),
reports the confirmed share per stratum with a 95% Wilson interval, and a commission-only
adjusted area. This is a proof-of-concept check, not a formal accuracy assessment: it measures
false positives only (no omission), uses 25 points per stratum and usually one interpreter.

A point counts as confirmed when grass_before == "y" and crop_after == "y".

Usage: python scripts/spotcheck_summarize.py
"""

import csv
import json
import math
from pathlib import Path

# v0.2 statewide areas, 2016-2024 (ha)
AREA_CONSERVATIVE = 63_821            # codes 11-19
AREA_UPPER = 128_736                  # codes 1-19
AREA_UPPER_ONLY = AREA_UPPER - AREA_CONSERVATIVE


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return p, max(0.0, centre - half), min(1.0, centre + half)


def main(folder="data/spotcheck"):
    folder = Path(folder)
    strata = {r["id"]: r for r in csv.DictReader(open(folder / "spotcheck_points.csv"))}
    labels = list(csv.DictReader(open(folder / "spotcheck_labels_blind.csv")))
    done = [l for l in labels if l["grass_before"].strip() and l["crop_after"].strip()]
    print(f"Labelled {len(done)} of {len(labels)} points")

    result = {}
    for name in ("conservative", "upper_only"):
        rows = [l for l in done if strata[l["id"]]["stratum"] == name]
        k = sum(1 for l in rows if l["grass_before"].strip().lower() == "y"
                and l["crop_after"].strip().lower() == "y")
        p, lo, hi = wilson(k, len(rows))
        kinds = {}
        for l in rows:
            kinds[l["looks_like"].strip() or "blank"] = kinds.get(l["looks_like"].strip() or "blank", 0) + 1
        result[name] = {"n": len(rows), "confirmed": k, "share": p, "ci95": [lo, hi], "looks_like": kinds}
        print(f"{name:13s} confirmed {k}/{len(rows)} = {p:.0%} (95% CI {lo:.0%}-{hi:.0%}) | {kinds}")

    c, u = result["conservative"], result["upper_only"]
    adj = AREA_CONSERVATIVE * c["share"] + AREA_UPPER_ONLY * u["share"]
    adj_lo = AREA_CONSERVATIVE * c["ci95"][0] + AREA_UPPER_ONLY * u["ci95"][0]
    adj_hi = AREA_CONSERVATIVE * c["ci95"][1] + AREA_UPPER_ONLY * u["ci95"][1]
    print(f"Commission-adjusted converted area: ~{adj:,.0f} ha (rough range {adj_lo:,.0f}-{adj_hi:,.0f})")
    print("Note: the rough range adds the per-stratum interval ends, so it is wider than a formal CI.")
    result["adjusted_area_ha"] = {"estimate": adj, "rough_range": [adj_lo, adj_hi]}
    (folder / "spotcheck_summary.json").write_text(json.dumps(result, indent=2))
    print(f"Saved {folder / 'spotcheck_summary.json'}")


if __name__ == "__main__":
    main()
