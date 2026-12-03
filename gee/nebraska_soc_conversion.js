// ============================================================================
// Nebraska: soil carbon on grassland converted to cropland, 2015–2024
// Google Earth Engine Code Editor script (JavaScript)
//
// What it does (no modelling):
//   1. SOC stock 0–30 cm (Mg C/ha) from SOLUS100: SOC % x bulk density x depth,
//      integrated over the 0, 5, 15 and 30 cm prediction depths (trapezoid rule).
//   2. Grassland or pasture/hay converted to cultivated crops, from Annual NLCD.
//   3. Per county: hectares converted per year, and the SOC stock sitting on
//      that land ("carbon exposed to conversion" - NOT measured carbon loss).
//
// Output: one CSV (93 rows) exported to Google Drive, joined to the map by GEOID.
// ============================================================================

// ---------- Settings ---------------------------------------------------------
var START = 2015;      // baseline year: land must be grassland/pasture here
var END = 2024;        // last Annual NLCD year in the community catalog
var PRE_YEARS = 3;     // grassland/pasture in each of START-2 .. START
var POST_YEARS = 2;    // crops in every year from conversion through END (>= 2 years)
var CONF_MIN = 50;     // NLCD land cover confidence (1-100, uncalibrated) at START and END; set 0 to switch off

// Unit check: SOLUS soc is documented as %, bd as g/cm3. Run once, read the
// printed medians, and change these if values are 10x or 100x off
// (Nebraska topsoil SOC should print roughly 0.5-3, bulk density 1.1-1.6).
var SOC_SCALE = 1;
var BD_SCALE = 1;

// ---------- Inputs -----------------------------------------------------------
var counties = ee.FeatureCollection('TIGER/2018/Counties')
  .filter(ee.Filter.eq('STATEFP', '31'));            // Nebraska = 31
var nebraska = counties.geometry();

var soc = ee.Image('USDA/SOLUS100/V0/soc');
var bd = ee.Image('USDA/SOLUS100/V0/bd');

var lc = ee.ImageCollection('projects/sat-io/open-datasets/USGS/ANNUAL_NLCD/LANDCOVER');
var conf = ee.ImageCollection('projects/sat-io/open-datasets/USGS/ANNUAL_NLCD/LANDCOVER_CONFIDENCE');

// Pick one year's image, by date if images carry dates, else by name.
function byYear(col, y) {
  var byDate = col.filterDate(y + '-01-01', (y + 1) + '-01-01');
  var byName = col.filter(ee.Filter.stringContains('system:index', String(y)));
  return ee.Image(ee.Algorithms.If(byDate.size().gt(0), byDate.first(), byName.first())).select(0);
}

// ---------- 0. Checks to read in the Console ---------------------------------
print('Annual NLCD images found:', lc.size());
print('First NLCD image (check its date/name):', lc.first());
print('Median SOC (%) and bulk density (g/cm3) at 0 cm, Nebraska:',
  soc.select('r_0_cm_p').rename('soc_0cm')
    .addBands(bd.select('r_0_cm_p').rename('bd_0cm'))
    .reduceRegion({reducer: ee.Reducer.median(), geometry: nebraska, scale: 1000, maxPixels: 1e10}));

// ---------- 1. SOC stock 0-30 cm (Mg C/ha) -----------------------------------
// Mg C/ha = SOC (%) x BD (g/cm3) x thickness (cm)
function density(d) {
  return soc.select('r_' + d + '_cm_p').divide(SOC_SCALE)
    .multiply(bd.select('r_' + d + '_cm_p').divide(BD_SCALE));
}
var stock = density(0).add(density(5)).divide(2).multiply(5)       // 0-5 cm
  .add(density(5).add(density(15)).divide(2).multiply(10))         // 5-15 cm
  .add(density(15).add(density(30)).divide(2).multiply(15))        // 15-30 cm
  .rename('stock');

// ---------- 2. Conversion ------------------------------------------------------
var GRASS = 71, PASTURE = 81, CROP = 82;

// Grassland or pasture/hay in every one of the PRE_YEARS ending at START
var pre = ee.Image(1);
for (var y = START - PRE_YEARS + 1; y <= START; y++) {
  var c = byYear(lc, y);
  pre = pre.and(c.eq(GRASS).or(c.eq(PASTURE)));
}
var startClass = byYear(lc, START);

// Earliest year from which the pixel stayed in crops through END
var stillCrop = ee.Image(1);
var convYear = ee.Image(0);
for (var y2 = END; y2 > START; y2--) {
  stillCrop = stillCrop.and(byYear(lc, y2).eq(CROP));
  convYear = convYear.where(stillCrop, y2);
}

var confOK = ee.Image(1);
if (CONF_MIN > 0) {
  confOK = byYear(conf, START).gte(CONF_MIN).and(byYear(conf, END).gte(CONF_MIN));
}

// Converted = grass/pasture before, crops for >= POST_YEARS through END
var converted = pre.and(convYear.gt(0)).and(convYear.lte(END - POST_YEARS + 1)).and(confOK);
var LAST_CONV = END - POST_YEARS + 1;   // 2023 with the defaults

// ---------- 3. Per-county totals ---------------------------------------------
var ha = ee.Image.pixelArea().divide(1e4);
var bands = ee.Image([]);
var names = [];
for (var y3 = START + 1; y3 <= LAST_CONV; y3++) {
  var a = ha.updateMask(converted.and(convYear.eq(y3))).unmask(0);
  bands = bands.addBands(a.rename('ha_' + y3)).addBands(a.multiply(stock).unmask(0).rename('mg_' + y3));
  names.push('ha_' + y3, 'mg_' + y3);
}
bands = bands
  .addBands(ha.updateMask(converted.and(startClass.eq(GRASS))).unmask(0).rename('ha_grass'))
  .addBands(ha.updateMask(converted.and(startClass.eq(PASTURE))).unmask(0).rename('ha_pasture'));
names.push('ha_grass', 'ha_pasture');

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
  description: 'nebraska_soc_conversion',
  fileFormat: 'CSV',
  selectors: ['GEOID', 'NAME', 'soc_stock_mean'].concat(names)
});

// ---------- Optional: look at the layers in the Code Editor map --------------
Map.centerObject(counties, 7);
Map.addLayer(stock.clip(nebraska), {min: 20, max: 90, palette: ['f3e9d8', 'cfa774', '8e5c33', '3f2712']}, 'SOC stock 0-30 cm (Mg C/ha)');
Map.addLayer(convYear.updateMask(converted).clip(nebraska), {min: START + 1, max: LAST_CONV, palette: ['fbf1c7', 'e5c158', 'a67c1a', '4e3a08']}, 'Converted to crops (year)');
Map.addLayer(ee.Image().paint(counties, 0, 1), {palette: ['555555']}, 'Counties');
