#!/usr/bin/env bash
# Step 0 for the maps: Nebraska boundaries from Census TIGER 2018, and a Nebraska-only copy of the
# 30 m converted-fields raster in which everything outside the state line is no data (255).
#
# Inputs (raw/, never modified):
#   raw/tiger2018/tl_2018_us_county.zip   https://www2.census.gov/geo/tiger/TIGER2018/COUNTY/
#   raw/nebraska_converted_fields_30m.tif notebook step 9 export
# Outputs (outputs/):
#   outputs/boundaries.gpkg                      layers ne_counties, ne_state, neighbour_states (NAD83 lon/lat)
#   outputs/nebraska_converted_fields_30m_ne.tif same grid and codes; 0 outside Nebraska -> 255
#
# Run from anywhere: bash scripts/00_prepare_layers.sh
set -euo pipefail
cd "$(dirname "$0")/.."

TIGER=/vsizip/raw/tiger2018/tl_2018_us_county.zip/tl_2018_us_county.shp
RAW=raw/nebraska_converted_fields_30m.tif
OUT=outputs
GPKG=$OUT/boundaries.gpkg
FIXED=$OUT/nebraska_converted_fields_30m_ne.tif
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT"
rm -f "$GPKG" "$FIXED"

echo "1/4 Boundaries from TIGER 2018"
# Nebraska counties (state code 31), the same source Earth Engine used (TIGER/2018/Counties)
ogr2ogr -f GPKG "$GPKG" "$TIGER" -nln ne_counties -nlt PROMOTE_TO_MULTI \
  -where "STATEFP = '31'" -select GEOID,NAME,ALAND,AWATER
# Nebraska outline: union of its counties
ogr2ogr -f GPKG -update "$GPKG" "$GPKG" -nln ne_state -nlt PROMOTE_TO_MULTI -dialect SQLite \
  -sql "SELECT ST_Union(geom) AS geom FROM ne_counties"
# Neighbouring states, outlines only, for map context: CO 08, IA 19, KS 20, MO 29, SD 46, WY 56
ogr2ogr -f GPKG -update "$GPKG" "$TIGER" -nln neighbour_states -nlt PROMOTE_TO_MULTI -dialect SQLite \
  -sql "SELECT STATEFP, ST_Union(GEOMETRY) AS geom FROM tl_2018_us_county
        WHERE STATEFP IN ('08','19','20','29','46','56') GROUP BY STATEFP"

echo "2/4 Nebraska outline in the raster's own projection (native Annual NLCD Albers, WGS84)"
gdalsrsinfo -o wkt "$RAW" > "$TMP/raster.wkt"
ogr2ogr -f GPKG "$TMP/ne_state_raster_crs.gpkg" "$GPKG" ne_state -t_srs "$TMP/raster.wkt"

echo "3/4 Inside-Nebraska mask on the raster's exact grid (pixel centre inside the state = 1)"
gdal_create -if "$RAW" -ot Byte -burn 0 -co COMPRESS=LZW "$TMP/mask.tif"
gdal_rasterize -q -burn 1 -l ne_state "$TMP/ne_state_raster_crs.gpkg" "$TMP/mask.tif"

echo "4/4 Set only the 0 (not converted) pixels outside Nebraska to 255; codes 1-19 are never changed"
gdal_calc --quiet -A "$RAW" -B "$TMP/mask.tif" --outfile "$TMP/fixed.tif" \
  --calc "where((A == 0) & (B == 0), 255, A)" --type Byte --NoDataValue 255 --co COMPRESS=LZW
gdal_translate -q -of COG -co COMPRESS=LZW -co RESAMPLING=NEAREST "$TMP/fixed.tif" "$FIXED"

echo "Done: $GPKG and $FIXED"
