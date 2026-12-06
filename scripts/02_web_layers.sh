#!/usr/bin/env bash
# Light county and state outlines for map.html, from outputs/boundaries.gpkg (scripts/00_prepare_layers.sh).
# Simplified to about 30 m (0.0003 degrees) and rounded to 5 decimals (about 1 m), WGS84 lon/lat.
#
# Output (committed; loaded by map.html):
#   data/ne_counties.geojson   93 counties: GEOID, NAME
#   data/ne_state.geojson      Nebraska outline (also used to dim the map outside the state)
#
# Run from anywhere: bash scripts/02_web_layers.sh
set -euo pipefail
cd "$(dirname "$0")/.."

GPKG=outputs/boundaries.gpkg
TOL=0.0003
rm -f data/ne_counties.geojson data/ne_state.geojson
ogr2ogr -f GeoJSON data/ne_counties.geojson "$GPKG" ne_counties -t_srs EPSG:4326 \
  -select GEOID,NAME -simplify "$TOL" -lco COORDINATE_PRECISION=5 -lco RFC7946=YES
ogr2ogr -f GeoJSON data/ne_state.geojson "$GPKG" ne_state -t_srs EPSG:4326 \
  -simplify "$TOL" -lco COORDINATE_PRECISION=5 -lco RFC7946=YES
echo "Done: $(du -h data/ne_counties.geojson | cut -f1) counties, $(du -h data/ne_state.geojson | cut -f1) state outline"
