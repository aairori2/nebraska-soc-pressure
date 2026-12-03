// ============================================================================
// Nebraska: soil carbon on grassland converted to cropland, 2016-2024
// Google Earth Engine Code Editor script (JavaScript). Same method as
// notebooks/nebraska_soc_conversion.ipynb.
//
// What it does (no modelling):
//   1. SOC stock 0-30 cm (Mg C/ha) from SOLUS100: SOC % x fine-earth bulk
//      density x (1 - rock fragments) x depth, trapezoid rule over 0/5/15/30 cm.
//   2. Grassland or pasture/hay converted to cultivated crops, from Annual NLCD.
//   3. Per county: hectares converted per year, and the SOC stock on that land
//      ("carbon exposed to conversion" - NOT measured carbon loss).
//
// Run twice for the range used on the map:
//   CONF_MIN = 50, FILE_NAME = 'nebraska_soc_conversion'        (conservative)
//   CONF_MIN = 0,  FILE_NAME = 'nebraska_soc_conversion_conf0'  (upper bound)
// ============================================================================

// ---------- Settings ---------------------------------------------------------
var START = 2015;      // baseline year: land must be grassland/pasture here
var END = 2025;        // last Annual NLCD land-cover year in the Earth Engine copy
var CONF_END = 2024;   // last Annual NLCD confidence year (check the Console output)
var PRE_YEARS = 3;     // grassland/pasture in each of START-2 .. START
var POST_YEARS = 2;    // crops in every year from conversion through END (>= 2 years)
var CONF_MIN = 50;     // land-cover confidence (1-100, uncalibrated) at START and CONF_END; 0 = upper bound

// SOLUS storage scales, confirmed 2026-12-03 from Nebraska medians at 0 cm:
// raw SOC 1121 -> 1.12 %, raw bulk density 153 -> 1.53 g/cm3, rock fragments in whole %.
var SOC_SCALE = 1000;
var BD_SCALE = 100;
var FRAG_SCALE = 1;
var FILE_NAME = 'nebraska_soc_conversion';

// ---------- Inputs -----------------------------------------------------------
var counties = ee.FeatureCollection('TIGER/2018/Counties')
  .filter(ee.Filter.eq('STATEFP', '31'));            // Nebraska = 31
var nebraska = counties.geometry();

// SOLUS images by their real names ('bd' on the catalog page does not exist)
var solus = ee.ImageCollection('USDA/SOLUS100/V0');
function solusImage(name) {
  return ee.Image(solus.filter(ee.Filter.eq('system:index', name)).first());
}
var soc = solusImage('soc');
var bd = solusImage('dbovendry');
var frag = solusImage('fragvol');

var lc = ee.ImageCollection('projects/sat-io/open-datasets/USGS/ANNUAL_NLCD/LANDCOVER');
var conf = ee.ImageCollection('projects/sat-io/open-datasets/USGS/ANNUAL_NLCD/LANDCOVER_CONFIDENCE');

// Pick one year's image, by date if images carry dates, else by name.
function byYear(col, y) {
  var byDate = col.filterDate(y + '-01-01', (y + 1) + '-01-01');
  var byName = col.filter(ee.Filter.stringContains('system:index', String(y)));
  return ee.Image(ee.Algorithms.If(byDate.size().gt(0), byDate.first(), byName.first())).select(0);
}

// ---------- 0. Checks to read in the Console ---------------------------------
print('SOLUS images:', solus.aggregate_array('system:index'));
print('Land cover images (expect 41):', lc.size(), 'Confidence images (expect 40):', conf.size());
print('Confidence image for CONF_END found:', conf.filterDate(CONF_END + '-01-01', (CONF_END + 1) + '-01-01').size());
print('Scaled medians at 0 cm (expect SOC ~1.12 %, BD ~1.53 g/cm3):',
  soc.select('r_0_cm_p').divide(SOC_SCALE).rename('soc_pct')
    .addBands(bd.select('r_0_cm_p').divide(BD_SCALE).rename('bd_gcm3'))
    .reduceRegion({reducer: ee.Reducer.median(), geometry: nebraska, scale: 1000, maxPixels: 1e10}));

// ---------- 1. SOC stock 0-30 cm (Mg C/ha) -----------------------------------
// Mg C/ha = SOC (%) x fine-earth BD (g/cm3) x (1 - rock fraction) x thickness (cm)
function density(d) {
  var rock = frag.select('r_' + d + '_cm_p').divide(FRAG_SCALE).divide(100).clamp(0, 1);
  return soc.select('r_' + d + '_cm_p').divide(SOC_SCALE)
    .multiply(bd.select('r_' + d + '_cm_p').divide(BD_SCALE))
    .multiply(ee.Image(1).subtract(rock));
}
var stock = density(0).add(density(5)).divide(2).multiply(5)       // 0-5 cm
  .add(density(5).add(density(15)).divide(2).multiply(10))         // 5-15 cm
  .add(density(15).add(density(30)).divide(2).multiply(15))        // 15-30 cm
  .rename('stock');
print('State mean SOC stock, 0-30 cm (expect ~40.7 Mg C/ha):',
  stock.reduceRegion({reducer: ee.Reducer.mean(), geometry: nebraska, scale: 1000, maxPixels: 1e10}));

// ---------- 2. Conversion ------------------------------------------------------
var GRASS = 71, PASTURE = 81, CROP = 82;

var pre = ee.Image(1);
for (var y = START - PRE_YEARS + 1; y <= START; y++) {
  var c = byYear(lc, y);
  pre = pre.and(c.eq(GRASS).or(c.eq(PASTURE)));
}
var startClass = byYear(lc, START);

var stillCrop = ee.Image(1);
var convYear = ee.Image(0);
for (var y2 = END; y2 > START; y2--) {
  stillCrop = stillCrop.and(byYear(lc, y2).eq(CROP));
  convYear = convYear.where(stillCrop, y2);
}

var confOK = ee.Image(1);
if (CONF_MIN > 0) {
  confOK = byYear(conf, START).gte(CONF_MIN).and(byYear(conf, CONF_END).gte(CONF_MIN));
}

var LAST_CONV = END - POST_YEARS + 1;   // 2024 with the defaults
var converted = pre.and(convYear.gt(0)).and(convYear.lte(LAST_CONV)).and(confOK);
print('Statewide converted (ha; expect ~63,818 at CONF_MIN 50, ~128,728 at 0):',
  ee.Image.pixelArea().divide(1e4).updateMask(converted)
    .reduceRegion({reducer: ee.Reducer.sum(), geometry: nebraska, scale: 30, maxPixels: 1e13, tileScale: 4}));

// ---------- 3. Per-county totals ---------------------------------------------
var ha = ee.Image.pixelArea().divide(1e4);
var bandList = [];
var names = [];
for (var y3 = START + 1; y3 <= LAST_CONV; y3++) {
  var a = ha.updateMask(converted.and(convYear.eq(y3))).unmask(0);
  bandList.push(a.rename('ha_' + y3), a.multiply(stock).unmask(0).rename('mg_' + y3));
  names.push('ha_' + y3, 'mg_' + y3);
}
bandList.push(ha.updateMask(converted.and(startClass.eq(GRASS))).unmask(0).rename('ha_grass'));
bandList.push(ha.updateMask(converted.and(startClass.eq(PASTURE))).unmask(0).rename('ha_pasture'));
names.push('ha_grass', 'ha_pasture');
var bands = ee.Image.cat(bandList);

var out = counties.map(function (f) {
  var sums = bands.reduceRegion({
    reducer: ee.Reducer.sum(), geometry: f.geometry(), scale: 30,
    maxPixels: 1e13, tileScale: 4
  });
  var meanStock = stock.reduceRegion({
    reducer: ee.Reducer.mean(), geometry: f.geometry(), scale: 100, maxPixels: 1e12
  }).get('stock');
  return ee.Feature(null, sums)
    .set('GEOID', f.get('GEOID'), 'NAME', f.get('NAME'), 'soc_stock_mean', meanStock);
});

Export.table.toDrive({
  collection: out,
  description: FILE_NAME,
  folder: 'nebraska_soc',
  fileNamePrefix: FILE_NAME,
  fileFormat: 'CSV',
  selectors: ['GEOID', 'NAME', 'soc_stock_mean'].concat(names)
});

// ---------- Optional: look at the layers in the Code Editor map --------------
Map.centerObject(counties, 7);
Map.addLayer(stock.clip(nebraska), {min: 15, max: 70, palette: ['f3e9d8', 'cfa774', '8e5c33', '3f2712']}, 'SOC stock 0-30 cm (Mg C/ha)');
Map.addLayer(convYear.updateMask(converted).clip(nebraska), {min: START + 1, max: LAST_CONV, palette: ['fbf1c7', 'e5c158', 'a67c1a', '4e3a08']}, 'Converted to crops (year)');
Map.addLayer(ee.Image().paint(counties, 0, 1), {palette: ['555555']}, 'Counties');
