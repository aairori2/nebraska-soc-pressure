"""Build about.html (limitations, method, sources) from the Markdown docs, so the map can link to
them on the site itself. Rerun after editing docs/limitations.md or docs/methods.md.

Run from the repo root:  .venv/bin/python scripts/04_about_page.py
"""
import re
from pathlib import Path

from markdown_it import MarkdownIt

REPO = Path(__file__).resolve().parents[1]
MD = MarkdownIt('commonmark').enable('table')

SOURCES = """## Sources

| Data | Publisher | Used for |
|---|---|---|
| [SOLUS100](https://developers.google.com/earth-engine/datasets/catalog/USDA_SOLUS100_V0) | USDA-NRCS | Soil organic carbon, bulk density and rock fragments, 100 m |
| [Annual NLCD](https://doi.org/10.5066/P94UXNTS), read from a [community Earth Engine copy](https://gee-community-catalog.org/projects/annual_nlcd/) | U.S. Geological Survey | Yearly land cover and its confidence, 30 m |
| TIGER 2018 counties | U.S. Census Bureau | County and state boundaries |
| [USGS Imagery Only](https://www.usgs.gov/programs/national-geospatial-program/national-map) | U.S. Geological Survey | Map background only |
"""

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Limitations, method and sources: Nebraska converted grassland (preliminary)</title>
<meta name="description" content="Limitations, method and data sources behind the preliminary map of Nebraska grassland converted to cropland, 2016-2024.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
:root{--bg:#ffffff;--ink:#1d1d1b;--mute:#5f5d58;--line:#e3e1dc;--soft:#f6f5f2;--focus:#167d88;color-scheme:light}
:root[data-theme=dark]{--bg:#141414;--ink:#ecebe8;--mute:#a3a19c;--line:#2e2e2e;--soft:#232323;--focus:#89d1d3;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "IBM Plex Sans",system-ui,sans-serif}
main{max-width:760px;margin:0 auto;padding:28px 20px 64px}
a{color:var(--focus)}
nav{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;margin-bottom:28px}
h1{font-size:26px;line-height:1.25;margin:0 0 8px}
h2{font-size:22px;margin:48px 0 12px;padding-top:20px;border-top:1px solid var(--line)}
h3{font-size:17px;margin:28px 0 6px}
p,li{overflow-wrap:anywhere}
code{font:0.88em "IBM Plex Mono",ui-monospace,monospace;background:var(--soft);padding:1px 4px;border-radius:3px}
.tbl{overflow-x:auto}
table{border-collapse:collapse;font-size:14px;width:100%}
th,td{text-align:left;vertical-align:top;padding:7px 12px 7px 0;border-bottom:1px solid var(--line);min-width:110px}
.mute{color:var(--mute)}
</style>
<script>document.documentElement.dataset.theme = localStorage.getItem('soc-map-theme') || 'light';</script>
</head>
<body>
<main>
<nav><a href="map.html">← Back to the map</a><a href="#limitations">Limitations</a><a href="#method">Method</a><a href="#sources">Sources</a></nav>
<h1>About this map</h1>
<p class="mute">Preliminary proof of concept: Nebraska grassland and pasture converted to cropland, 2016–2024, and the soil carbon on that land.</p>
@@BODY@@
</main>
</body>
</html>
"""


def section(md):
    """Render Markdown one heading level down, with no links to files that are not web pages."""
    md = re.sub(r'\[([^\]]+)\]\((?!https?://|#)[^)]+\)', r'\1', md)
    md = re.sub(r'^(#+) ', r'#\1 ', md, flags=re.M)
    md = re.sub(r'(?<![(<\[])(https?://\S+?)(?=\.?(?:\s|$))', r'<\1>', md)
    html = MD.render(md)
    html = re.sub(r'<h2>(\w+)', lambda m: f'<h2 id="{m[1].lower()}">{m[1]}', html)
    return html.replace('<table>', '<div class="tbl"><table>').replace('</table>', '</table></div>')


def main():
    docs = [(REPO / 'docs' / f).read_text(encoding='utf-8') for f in ('limitations.md', 'methods.md')]
    body = ''.join(section(d) for d in docs) + section(SOURCES.replace('## ', '# ', 1))
    (REPO / 'about.html').write_text(PAGE.replace('@@BODY@@', body), encoding='utf-8')
    print('Wrote about.html')


if __name__ == '__main__':
    main()
