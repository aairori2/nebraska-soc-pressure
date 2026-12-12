"""Static map: share of land converted from grassland/pasture to cropland per ~2 km cell,
Nebraska 2016-2024 (conservative run), with an inset of the 30 m fields in one county.

Inputs:  outputs/nebraska_converted_fields_30m_ne.tif, outputs/boundaries.gpkg (scripts/00),
         data/nebraska_soc_conversion*.csv (county totals, for the numbers in the text)
Outputs: figures/nebraska_conversion_map.png (and .svg for polishing),
         outputs/conversion_share_2km.tif (the density grid, for QGIS)

Run from the repo root:  .venv/bin/python scripts/03_static_map.py
"""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Rectangle
from numpy.lib.stride_tricks import sliding_window_view

REPO = Path(__file__).resolve().parents[1]
RASTER = REPO / 'outputs/nebraska_converted_fields_30m_ne.tif'
GPKG = REPO / 'outputs/boundaries.gpkg'
FIG_DIR, OUT_DIR = REPO / 'figures', REPO / 'outputs'

# ---- words (edit freely) ------------------------------------------------------------------------
HEADLINE = '{ha_k:,} to {ha_up_k:,} hectares of Nebraska\ngrassland converted to cropland'
SUBTITLE = ('Preliminary. Grassland and pasture that became continuously cropped land in 2016–2024.\n'
            'The map shows the conservative estimate, as a share of each 2 km cell; the higher figure\n'
            'also counts pixels with low land-cover confidence.')
HERO = '{tg:.1f}–{tg_up:.1f} million tonnes'
HERO_TEXT = ('of soil organic carbon in the top 30 cm sits\non that land: carbon exposed to conversion,\n'
             'not measured loss')
LEGEND_TITLE, LEGEND_SUB = 'Land converted', 'share of each 2 km cell, 2016–2024'
INSET_COUNTY = 'Cherry'                          # the inset shows the densest window inside this county
INSET_TITLE = '{county} County,\nin the Sandhills'
INSET_SUB = ('{ha:,} hectares converted (conservative), on\nsandy soils holding {stock:.0f} Mg C/ha (state: {state:.0f}).\n'
             'In this window: mostly centre-pivot circles.')
SOURCE = ('Preliminary proof of concept; limitations are listed on the interactive map\'s website. Conservative: '
          'land-cover confidence at least\n50 in 2015 and 2024. Source: USGS Annual NLCD; USDA-NRCS SOLUS100; '
          'US Census TIGER 2018. Analysis and map: Aldi Airori')
STATE_MEAN_STOCK = 40.7                          # Mg C/ha, all Nebraska land (notebook step 4)

# ---- design -------------------------------------------------------------------------------------
FIGSIZE = (10, 10 / 0.825)                       # portrait, same proportions as the reference layout
BLOCK = 67                                       # 67 px x 30 m = 2.01 km cells
INSET = (6, 16)                                  # inset window in 2 km cells: 12 x 32 km
BANDS = [0, 1e-9, 1, 2, 5, 101]                  # share %: none | <1 | 1-2 | 2-5 | >=5
BAND_LABELS = ['none', 'under 1%', '1–2%', '2–5%', '5% or more']
RAMP = ['#f6efe5', '#edc8a0', '#e29758', '#c8521c', '#8a2c0b']        # validated, light
FIELDS = ['#d65d00', '#aa3300', '#7c0206']                            # 2016-18, 2019-21, 2022-24
PERIOD_LABELS = ['2016–2018', '2019–2021', '2022–2024']
INK, BODY, MUTE, HERO_INK = '#1a1a1a', '#3a3936', '#6b6964', '#9c4a12'
NEIGHBOUR, STATE_LINE, COUNTY_LINE = '#eceeef', '#7f8a91', '#ffffff'
SERIF, SANS = 'Noto Serif Display', 'Noto Sans'
L, R = 0.06, 0.94                                # page margins (figure fraction)


def block_sum(mask, b):
    h, w = (mask.shape[0] // b) * b, (mask.shape[1] // b) * b
    return mask[:h, :w].reshape(h // b, b, w // b, b).sum(axis=(1, 3), dtype=np.int64)


def hex_rgb(h):
    return tuple(int(h[n:n + 2], 16) / 255 for n in (1, 3, 5))


def main():
    FIG_DIR.mkdir(exist_ok=True)
    with rasterio.open(RASTER) as r:
        a, T, crs, prof = r.read(1), r.transform, r.crs, r.profile
    wkt = crs.to_wkt()

    # ---- density grid
    inside = block_sum(a != 255, BLOCK)
    cons = block_sum((a >= 11) & (a <= 19), BLOCK)
    share = np.where(inside > 0.25 * BLOCK ** 2, 100 * cons / np.maximum(inside, 1), np.nan)
    gt = rasterio.Affine(T.a * BLOCK, 0, T.c, 0, T.e * BLOCK, T.f)
    prof.update(driver='GTiff', dtype='float32', nodata=-1, width=share.shape[1], height=share.shape[0],
                transform=gt, compress='deflate', tiled=False)
    for k in ('blockxsize', 'blockysize'):
        prof.pop(k, None)
    with rasterio.open(OUT_DIR / 'conversion_share_2km.tif', 'w', **prof) as dst:
        dst.write(np.nan_to_num(share, nan=-1).astype('float32'), 1)

    # ---- numbers from the county tables
    c50 = pd.read_csv(REPO / 'data/nebraska_soc_conversion.csv')
    c0 = pd.read_csv(REPO / 'data/nebraska_soc_conversion_conf0.csv')
    ha, mg = c50.filter(regex=r'^ha_2').sum().sum(), c50.filter(regex=r'^mg_2').sum().sum()
    ha_up, mg_up = c0.filter(regex=r'^ha_2').sum().sum(), c0.filter(regex=r'^mg_2').sum().sum()
    row = c50[c50.NAME == INSET_COUNTY].iloc[0]
    county_ha, county_stock = row.filter(regex=r'^ha_2').sum(), row.soc_stock_mean

    # ---- boundaries in the raster's projection
    counties = gpd.read_file(GPKG, layer='ne_counties').to_crs(wkt)
    state = gpd.read_file(GPKG, layer='ne_state').to_crs(wkt)
    neighbours = gpd.read_file(GPKG, layer='neighbour_states').to_crs(wkt)
    poly = counties[counties.NAME == INSET_COUNTY].geometry.iloc[0]

    # ---- inset window: densest INSET-sized window whose cells all lie inside the county
    rows, cols = np.indices(cons.shape)
    cx, cy = gt * (cols.ravel() + 0.5, rows.ravel() + 0.5)
    in_county = gpd.GeoSeries(gpd.points_from_xy(cx, cy), crs=wkt).within(poly).to_numpy().reshape(cons.shape)
    full = sliding_window_view(in_county, INSET).all(axis=(2, 3))
    win = np.where(full, sliding_window_view(cons.astype(float), INSET).sum(axis=(2, 3)), -1)
    i, j = np.unravel_index(win.argmax(), win.shape)
    r0, c0_, r1, c1 = i * BLOCK, j * BLOCK, (i + INSET[0]) * BLOCK, (j + INSET[1]) * BLOCK
    x0, y1 = T * (c0_, r0)
    x1, y0 = T * (c1, r1)

    # ---- page
    plt.rcParams.update({'font.family': SANS, 'text.color': INK, 'svg.fonttype': 'none', 'axes.unicode_minus': False})
    fig = plt.figure(figsize=FIGSIZE, dpi=200, facecolor='white')
    fig.text(L, 0.962, HEADLINE.format(ha_k=int(round(ha, -3)), ha_up_k=int(round(ha_up, -3))), va='top', family=SERIF, weight='bold',
             size=31, linespacing=1.0)
    fig.text(L, 0.86, SUBTITLE, va='top', size=12.5, color=BODY,
             linespacing=1.3)

    # main map
    left, right = T.c, T.c + T.a * a.shape[1]
    bottom, top = T.f + T.e * a.shape[0], T.f
    ax = fig.add_axes([0.02, 0.40, 0.96, 0.385])
    neighbours.plot(ax=ax, color=NEIGHBOUR, edgecolor='white', linewidth=0.8)
    ext = [gt.c, gt.c + gt.a * share.shape[1], gt.f + gt.e * share.shape[0], gt.f]
    ax.imshow(np.ma.masked_invalid(share), cmap=ListedColormap(RAMP), norm=BoundaryNorm(BANDS, len(RAMP)),
              extent=ext, interpolation='nearest', zorder=2)
    counties.boundary.plot(ax=ax, color=COUNTY_LINE, linewidth=0.25, alpha=0.7, zorder=3)
    state.boundary.plot(ax=ax, color=STATE_LINE, linewidth=0.8, zorder=4)
    gpd.GeoSeries([poly], crs=wkt).boundary.plot(ax=ax, color=INK, linewidth=0.7, linestyle=(0, (2, 1.5)), zorder=5)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=INK, linewidth=1.2, zorder=6))
    pc = poly.representative_point()
    ax.text(pc.x, pc.y - 15000, f'{INSET_COUNTY} County', ha='center', va='center', size=10, style='italic',
            color=INK, zorder=7)
    pad = 15000
    ax.set_xlim(left - pad, right + pad); ax.set_ylim(bottom - pad, top + pad)
    ax.set_aspect('equal'); ax.axis('off')

    # row 1: hero number (left) and legend band (right)
    fig.text(L, 0.368, HERO.format(tg=mg / 1e6, tg_up=mg_up / 1e6), family=SERIF, weight='bold', size=28, color=HERO_INK, va='top')
    fig.text(L, 0.325, HERO_TEXT, size=12, va='top', color=BODY, linespacing=1.3)
    lx, sw_w = 0.56, 0.074
    fig.text(lx, 0.368, LEGEND_TITLE, family=SERIF, weight='bold', size=16, va='top')
    fig.text(lx, 0.343, LEGEND_SUB, size=11, color=MUTE, va='top')
    for k, (col, lab) in enumerate(zip(RAMP, BAND_LABELS)):
        x = lx + k * (sw_w + 0.003)
        fig.patches.append(Rectangle((x, 0.300), sw_w, 0.016, transform=fig.transFigure, facecolor=col,
                                     edgecolor='#c9c6bf', linewidth=0.6))
        fig.text(x + sw_w / 2, 0.293, lab, size=10, va='top', ha='center', color=BODY)

    # row 2: inset text (left) and the 30 m fields (right)
    fig.text(L, 0.225, INSET_TITLE.format(county=INSET_COUNTY), family=SERIF, weight='bold', size=16, va='top',
             linespacing=1.05)
    fig.text(L, 0.168, INSET_SUB.format(ha=int(round(county_ha)), stock=county_stock, state=STATE_MEAN_STOCK),
             size=11, color=BODY, va='top', linespacing=1.25)
    for k, (col, lab) in enumerate(zip(FIELDS, PERIOD_LABELS)):
        xx = L + k * 0.105
        fig.patches.append(Rectangle((xx, 0.087), 0.02, 0.012, transform=fig.transFigure, facecolor=col))
        fig.text(xx + 0.027, 0.093, lab, size=10, va='center')
    sub = a[r0:r1, c0_:c1]
    rgba = np.zeros(sub.shape + (4,))
    rgba[sub != 255] = (*hex_rgb(RAMP[0]), 1)                    # inside Nebraska, not converted
    for k, col in enumerate(FIELDS):
        rgba[np.isin(sub, [11 + 3 * k, 12 + 3 * k, 13 + 3 * k])] = (*hex_rgb(col), 1)
    iax = fig.add_axes([0.40, 0.062, R - 0.40, 0.165])
    iax.imshow(rgba, extent=[x0, x1, y0, y1], interpolation='nearest')
    iax.set_xlim(x0, x1); iax.set_ylim(y0, y1); iax.set_xticks([]); iax.set_yticks([]); iax.set_aspect('equal')
    for sp in iax.spines.values():
        sp.set_color(INK); sp.set_linewidth(1.2)
    iax.add_patch(Rectangle((x1 - 3800, y0 + 300), 3500, 1900, facecolor='white', alpha=0.85, lw=0))
    iax.plot([x1 - 3500, x1 - 500], [y0 + 800] * 2, color=INK, lw=2, solid_capstyle='butt')
    iax.text(x1 - 2000, y0 + 1100, '3 km', ha='center', va='bottom', size=9)

    fig.text(L, 0.016, SOURCE, size=8.5, color=MUTE, va='bottom', linespacing=1.4)
    for ext_ in ('png', 'svg'):
        fig.savefig(FIG_DIR / f'nebraska_conversion_map.{ext_}', facecolor='white')
    print(f'Saved figures/nebraska_conversion_map.png/.svg ({FIGSIZE[0] * 200:.0f} x {FIGSIZE[1] * 200:.0f} px) | '
          f'{ha:,.0f} ha, {mg / 1e6:.2f} Tg C, upper bound {ha_up:,.0f} ha | inset: {INSET_COUNTY} County, '
          f'{cons[i:i + INSET[0], j:j + INSET[1]].sum() * 0.09:,.0f} ha in a '
          f'{INSET[0] * 2} x {INSET[1] * 2} km window (county {county_ha:,.0f} ha)')


if __name__ == '__main__':
    main()
