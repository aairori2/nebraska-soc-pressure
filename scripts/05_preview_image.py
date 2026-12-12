"""Link-preview image for map.html (1200 x 630 px), shown when the map address is shared.

Inputs:  outputs/conversion_share_2km.tif (scripts/03), outputs/boundaries.gpkg (scripts/00), data/*.csv
Output:  figures/map_preview.png
Run from the repo root:  .venv/bin/python scripts/05_preview_image.py
"""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from matplotlib.colors import BoundaryNorm, ListedColormap

REPO = Path(__file__).resolve().parents[1]
BANDS = [0, 1e-9, 1, 2, 5, 101]                                       # same bands as the static map
RAMP = ['#f6efe5', '#edc8a0', '#e29758', '#c8521c', '#8a2c0b']


def total(name, prefix):
    return pd.read_csv(REPO / 'data' / name).filter(regex=rf'^{prefix}_2').sum().sum()


def main():
    lo, hi = 'nebraska_soc_conversion.csv', 'nebraska_soc_conversion_conf0.csv'
    ha = [round(total(f, 'ha'), -2) for f in (lo, hi)]
    tg = [total(f, 'mg') / 1e6 for f in (lo, hi)]
    with rasterio.open(REPO / 'outputs/conversion_share_2km.tif') as r:
        share, b, wkt = r.read(1, masked=True), r.bounds, r.crs.to_wkt()
    counties = gpd.read_file(REPO / 'outputs/boundaries.gpkg', layer='ne_counties').to_crs(wkt)
    state = gpd.read_file(REPO / 'outputs/boundaries.gpkg', layer='ne_state').to_crs(wkt)

    plt.rcParams['font.family'] = 'Noto Sans'
    fig = plt.figure(figsize=(12, 6.3), dpi=100, facecolor='white')
    fig.text(0.045, 0.89, 'Grassland converted to cropland in Nebraska', fontsize=29, weight='bold', color='#1a1a1a', va='center')
    fig.text(0.045, 0.80, f'Preliminary · 2016–2024 · {ha[0]:,.0f}–{ha[1]:,.0f} ha holding '
             f'{tg[0]:.1f}–{tg[1]:.1f} million tonnes of soil carbon (0–30 cm)', fontsize=15, color='#3a3936', va='center')
    ax = fig.add_axes([0.045, 0.09, 0.91, 0.66])
    ax.imshow(share, cmap=ListedColormap(RAMP), norm=BoundaryNorm(BANDS, len(RAMP)),
              extent=[b.left, b.right, b.bottom, b.top], interpolation='nearest')
    counties.boundary.plot(ax=ax, color='white', linewidth=0.5)
    state.boundary.plot(ax=ax, color='#7f8a91', linewidth=1)
    x0, y0, x1, y1 = state.total_bounds
    ax.set_xlim(x0 - 5000, x1 + 5000); ax.set_ylim(y0 - 5000, y1 + 5000)
    ax.set_aspect('equal'); ax.axis('off')
    fig.text(0.045, 0.045, 'Darker = larger share of each 2 km cell converted (conservative estimate)',
             fontsize=12.5, color='#6b6964', va='center')
    fig.savefig(REPO / 'figures/map_preview.png')
    print('Wrote figures/map_preview.png')


if __name__ == '__main__':
    main()
