#!/usr/bin/env bash
# XYZ map tiles of the 30 m converted fields, zoom 6-12, for map.html.
#
# Each tile pixel stores the field_code itself (grey value 1-9 or 11-19; transparent = no
# conversion or outside Nebraska). The web page colours the codes when it draws them, so colours,
# the confidence toggle and the year filter can change without regenerating tiles.
#   1-9   converted 2016-2024 (1 = 2016), upper bound only (fails confidence >= 50)
#   11-19 converted 2016-2024 and passes confidence >= 50
# Zoom 12 is about 29 m per pixel at Nebraska's latitude, the native 30 m resolution.
# Resampling is nearest neighbour, so codes are never averaged into invalid values.
#
# Input:  outputs/nebraska_converted_fields_30m_ne.tif (from scripts/00_prepare_layers.sh)
# Output: tiles/fields/{z}/{x}/{y}.png (committed; served by GitHub Pages)
#
# Run from anywhere: bash scripts/01_make_tiles.sh
set -euo pipefail
cd "$(dirname "$0")/.."

SRC=outputs/nebraska_converted_fields_30m_ne.tif
OUT=tiles/fields
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

echo "1/2 Tile source: fields only (code 0 'not converted' becomes transparent, like outside Nebraska)"
gdal_calc --quiet -A "$SRC" --outfile "$TMP/fields_only.tif" \
  --calc "where(A == 0, 255, A)" --type Byte --NoDataValue 255 --co COMPRESS=LZW --co TILED=YES

echo "2/2 Tiles, zoom 6-12, nearest neighbour, empty tiles skipped"
rm -rf "$OUT"
gdal2tiles --xyz --zoom=6-12 --resampling=near --webviewer=none --exclude \
  --processes="${TILE_PROCESSES:-1}" "$TMP/fields_only.tif" "$OUT" > /dev/null   # TILE_PROCESSES=8 for parallel

# Index of the tiles that exist ("z/x/y" strings), so the page never requests the skipped empty ones
find "$OUT" -name '*.png' | sed -E "s#^$OUT/##; s#\.png\$##" | sort -V \
  | python3 -c 'import json, sys; json.dump([l.strip() for l in sys.stdin], sys.stdout, separators=(",", ":"))' \
  > "$OUT/index.json"

echo "Done: $(find "$OUT" -name '*.png' | wc -l) tiles, $(du -sh "$OUT" | cut -f1) in $OUT"
