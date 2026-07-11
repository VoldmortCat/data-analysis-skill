# ECharts Dashboard Rendering Debug Guide

## file:// Protocol Constraints (Chrome/Edge)

| Resource type | Works from file:// | Why |
|---|---|---|
| `<script src="https://cdn...">` | ✅ | HTTPS script tags allowed |
| `<script src="local.js">` | ❌ | Chrome blocks file:// from loading other file:// resources |
| `fetch()` / `XMLHttpRequest` to CDN | ❌ | file:// treated as unique origin → CORS blocked |
| Inline `<script>var data={...}</script>` | ✅ | No external request needed |
| `echarts.init()` in visible container | ✅ | Must be visible at init time |
| `echarts.init()` in `display:none` container | ❌ | Canvas gets 0 dimensions, never recovers |

## The display:none → display:block ECharts Trap

Symptom: `echarts.init()` + `setOption()` succeed, `chart.getWidth()` returns correct value,
canvas/SVG element exists, but map/chart is invisible. SVG renderer also fails. CSS `animation:fadeIn`
on the tab page is present.

### What does NOT work

| Approach | Result |
|---|---|
| `setTimeout(initGeo, 300)` retry loop | Fails — dimension is permanently 0 |
| Force-set `dom.style.width/height` before init | Chart technically has correct size but still invisible |
| Call `chart.resize()` after tab switch | Chart renders but still invisible |
| Switch to `renderer: 'svg'` | Same failure |
| Pre-init in hidden container, resize on tab click | Same failure |

All of these try to make ECharts work *inside* the `.page{display:none}` structure.
It doesn't work because the CSS animation interferes with ZRender's rendering pipeline.

### The Only Reliable Fix

**Move the container OUT of the tab structure.** Create it at page load in a permanently visible position.

```javascript
// Step 1: At page load, create container at a visible position
window.addEventListener('load', function() {
  var container = document.createElement('div');
  container.style.cssText = 'width:100%;height:520px;margin:0';
  document.querySelector('.ft').before(container); // before footer = always visible
  
  echarts.registerMap('china', CHINA_GEOJSON);
  var chart = echarts.init(container, 'dark');
  chart.setOption({/* map option */});
  window._geoChart = chart;
});

// Step 2: Tab click → just scroll + resize
function initGeo() {
  var c = document.getElementById('geo-map-container');
  if (c) c.scrollIntoView({behavior:'smooth'});
  if (window._geoChart) window._geoChart.resize();
}
```

## Isolating the Problem

Before trying any fix, create a **standalone test page** outside the dashboard:

```html
<script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
<div id="map" style="width:100%;height:520px"></div>
<script>
var GEO = { /* embedded GeoJSON */ };
echarts.registerMap('china', GEO);
var chart = echarts.init(document.getElementById('map'), 'dark');
chart.setOption({/* option */});
</script>
```

If this works but the dashboard doesn't → the issue is with the dashboard's page structure,
not ECharts or the map data.

## Diagnostic Console Checks

Run these in F12 Console after tab switch:

```javascript
var dom = document.getElementById('chart-container-id');
console.log('dimensions:', dom.clientWidth, dom.clientHeight);
console.log('canvas count:', dom.querySelectorAll('canvas').length);
console.log('chart instance:', dom._ec ? 'exists' : 'null');
if (dom._ec) dom._ec.showLoading();  // force spinner to confirm chart is alive
```
