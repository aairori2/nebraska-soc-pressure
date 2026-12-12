# Proof-of-concept wrap-up (today)

Checklist for finishing the public proof-of-concept repo. Give this file to Claude Code in VS Code.

**Scope decision (2026-12-07).** This repo, `nebraska-soc-pressure`, stays **public**. It is a preliminary proof of concept: the v0.2 method plus honest limitations and a 50-point spot check. All heavier work goes to a **new private repo** for the paper with UNL colleagues: the revised rule, reversion, the CRP split, the formal accuracy assessment, and any Sandhills or lab data.

**Do not** add `REVISION_PLAN_v0.3.md` to this repo. It belongs in the private one.

## Working rules

- Do one task at a time, show the diff, and wait for Aldi's OK.
- Ask before every commit and push.
- No Co-Authored-By, Claude or "Generated with" lines in commits or PRs.
- Do not change the v0.2 method or numbers. Only wording, documentation and the spot check change.

## Tasks

1. **Add the files.** Copy these in: `docs/limitations.md`, `scripts/spotcheck_sample.py`, `scripts/spotcheck_summarize.py` and `gee/spotcheck_viewer.js`. Add `rasterio` to `requirements.txt` (create the file if it doesn't exist, pinned from `.venv`), then `pip install rasterio`.
2. **Draw the sample.** Make sure the step 9 raster is in `raw/`, then run `python scripts/spotcheck_sample.py`. *Check:*
   - It prints pixel counts close to ~709,000 conservative and ~721,000 upper-only. Those are 63,821 ha and 64,915 ha divided by 0.09.
   - It writes 50 points to `data/spotcheck/`.
   - The seed is recorded in `spotcheck_meta.json`.
3. **Label (Aldi does this, about 1–1.5 hours).** Paste `data/spotcheck/spotcheck_points.js` into `gee/spotcheck_viewer.js`, in place of the example `pts` line. Run it in the Earth Engine Code Editor, then fill in `spotcheck_labels_blind.csv`. Don't open `spotcheck_points.csv` until labelling is finished.
4. **Summarize.** Run `python scripts/spotcheck_summarize.py`, then put the result in the "Spot-check result" line of `docs/limitations.md`. Report:
   - the confirmed share per stratum, with its 95% interval
   - the commission-adjusted area
   - the most common error type
5. **Fix the wording** in `map.html`, the static map script, `README.md` and `docs/methods.md`:
   - Replace "plowed up" with "converted to cropland".
   - Add the label **"Preliminary"** to the map title or subtitle and to the static map footer.
   - Always show the range: 63,800–128,700 ha and 2.8–6.0 million tonnes of soil carbon (0–30 cm). Say "carbon", not CO₂.
   - Year slider label: "Detected conversion year (not a trend; see Limitations)".
   - Add a "Limitations" link in the map footer and the README.
   - Label county rankings by metric (area or carbon).
6. **README top section.** Write a status line: "Preliminary proof of concept. A peer-reviewed study is in development separately." Then give a one-paragraph result with the range, the spot-check result in one sentence, and links to `docs/limitations.md` and `docs/methods.md`.
7. **Re-render the static map** with the new wording. *Check:* open the PNG and confirm no text overflows.
8. **CHANGELOG.** Add `v0.2.1`, covering limitations, the spot check, wording fixes and the preliminary labels.
9. **Merge and tag.** Push `maps`, open a PR to `main` for Aldi to review and merge, then tag `v0.2.1`. Make sure GitHub Pages serves from `main` and check the live `map.html` once.

## Done when

- The live map and the static PNG say "Preliminary", show the range, and link to Limitations.
- `docs/limitations.md` contains the spot-check numbers.
- Tag `v0.2.1` exists on `main`, and the repo is still public.
