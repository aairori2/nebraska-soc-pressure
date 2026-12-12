// Spot-check viewer for the converted-grassland proof of concept.
// Paste into the Earth Engine Code Editor (code.earthengine.google.com) and click Run.
//
// 1. Replace the example `pts` line below with the contents of data/spotcheck/spotcheck_points.js.
// 2. Pick a point id from the dropdown. The map zooms to the 30 m pixel (red square).
// 3. Toggle the NAIP layers (one per available year) and read the CDL list in the panel.
// 4. Fill in that id's row in data/spotcheck/spotcheck_labels_blind.csv:
//      grass_before  y/n/unsure  grass or pasture in the years before conversion?
//      crop_after    y/n/unsure  row crop (rows, pivot circle, tilled soil) after conversion?
//      looks_like    converted / hay_or_alfalfa / crp_or_grass / already_crop / other
//      confidence    1 low, 2 medium, 3 high
// The viewer deliberately does not show the conversion year or stratum, so labels stay blind.
// Judge "before" and "after" from the whole image series: a clear switch from grass to crop.

var pts = [{id: 1, lon: -98.0, lat: 41.0}];  // <- replace with spotcheck_points.js

var naip = ee.ImageCollection('USDA/NAIP/DOQQ');
var cdl = ee.ImageCollection('USDA/NASS/CDL');
var CDL_YEARS = ee.List.sequence(2012, 2024);

var panel = ui.Panel({style: {width: '340px', padding: '8px'}});
ui.root.insert(0, panel);
panel.add(ui.Label('Spot check: converted grassland', {fontWeight: 'bold', fontSize: '16px'}));
panel.add(ui.Label('Pick a point, toggle NAIP years in the Layers menu, then label it in the CSV.'));
var info = ui.Label('');
var cdlBox = ui.Panel();
var select = ui.Select({
  items: pts.map(function(p) { return String(p.id); }),
  placeholder: 'Point id',
  onChange: function(idStr) { showPoint(Number(idStr)); }
});
panel.add(select);
panel.add(info);
panel.add(ui.Label('CDL class at the point (USDA crop map):', {fontWeight: 'bold'}));
panel.add(cdlBox);
Map.setOptions('SATELLITE');

function showPoint(id) {
  var p = pts.filter(function(q) { return q.id === id; })[0];
  var pt = ee.Geometry.Point([p.lon, p.lat]);
  var pixel = pt.buffer(15).bounds();          // approximate 30 m pixel footprint
  Map.layers().reset();
  Map.centerObject(pt, 17);
  info.setValue('Point ' + id + '  (' + p.lat.toFixed(5) + ', ' + p.lon.toFixed(5) + ')');
  cdlBox.clear();
  cdlBox.add(ui.Label('Loading...'));

  // One NAIP layer per year with coverage at this point; the latest year is switched on.
  var here = naip.filterBounds(pt);
  here.aggregate_array('system:time_start').evaluate(function(times) {
    var years = [];
    (times || []).forEach(function(t) {
      var y = new Date(t).getUTCFullYear();
      if (years.indexOf(y) < 0) years.push(y);
    });
    years.sort();
    years.forEach(function(y, i) {
      var img = here.filter(ee.Filter.calendarRange(y, y, 'year')).mosaic();
      Map.addLayer(img, {bands: ['R', 'G', 'B'], min: 0, max: 255},
                   'NAIP ' + y, i === years.length - 1);
    });
    Map.addLayer(ee.Image().paint(ee.FeatureCollection([ee.Feature(pixel)]), 0, 2),
                 {palette: ['ff0000']}, 'Sample pixel (30 m)');
  });

  // CDL class name at the point for each year, as text.
  var rows = CDL_YEARS.map(function(y) {
    var col = cdl.filter(ee.Filter.calendarRange(y, y, 'year'));
    var img = ee.Image(col.first());
    var values = ee.List(img.get('cropland_class_values'));
    var names = ee.List(img.get('cropland_class_names'));
    var v = img.select('cropland').reduceRegion(ee.Reducer.first(), pt, 10).get('cropland');
    var name = ee.Algorithms.If(v, names.get(values.indexOf(v)), 'no data');
    return ee.String(ee.Number(y).format('%d')).cat(': ').cat(name);
  });
  rows.evaluate(function(list, err) {
    cdlBox.clear();
    if (err) { cdlBox.add(ui.Label('CDL lookup failed: ' + err)); return; }
    list.forEach(function(s) { cdlBox.add(ui.Label(s, {margin: '0 0 0 8px'})); });
  });
}
