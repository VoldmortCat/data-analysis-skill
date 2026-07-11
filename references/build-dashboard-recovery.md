# Build Multipage Dashboard Recovery Guide

## Status — ✅ FIXED (2026-07)

`scripts/build_multipage_dashboard.py` has been **rebuilt and is fully functional**.

### Architecture (post-fix)

The script no longer uses an inline `HTML_TEMPLATE` string (which caused f-string nesting depth errors). Instead:

```
scripts/
├── build_multipage_dashboard.py    ← Python wrapper (4KB, reads template)
├── dashboard_template.txt          ← HTML template (92KB, all the ECharts + CSS + JS)
```

- `dashboard_template.txt` is a complete working dashboard with `__DATA_JSON__`, `__N__`, `__TOTAL_REV__` etc. placeholders
- `build_multipage_dashboard.py` reads the template with `open().read()`, replaces placeholders, writes output
- To modify the dashboard layout/colors/charts, edit `dashboard_template.txt` — no Python changes needed
- Both files must be in the same `scripts/` directory

### How to regenerate

```bash
python scripts/build_multipage_dashboard.py 数据.csv 赛博大屏.html
```

### What the template contains

- 7 tab pages (overview/city/category/trend/customer/risk/geo)
- ECharts jsDelivr CDN (not expired pyecharts)
- China map at page bottom with embedded GeoJSON
- C2P city→province mapping (short names matching GeoJSON)
- All 34 provinces with 0 for missing data
- Black labels on map
- Direct init (no load handler)
- scrollIntoView for geo tab click

## Working Reference File

The last known-good generated dashboard is at:

```
C:\Users\13714\Desktop\销售数据分析报告\test_hardcoded.html
```

This file was generated via `execute_code` + Python `open().write()`, bypassing the broken script. It contains:
- jsDelivr ECharts CDN
- Embedded China GeoJSON (short province names)
- All 34 provinces with 0 for missing data
- Black labels (#000)
- Direct initialization (no load handler, no tab-switch dependency)
- 13 provinces with real data from CSV

## Recovery Approach

To rebuild the script, the HTML_TEMPLATE must be reconstructed from scratch. The approach:

1. Open the working `test_hardcoded.html` as the template body
2. Add `__DATA_JSON__`, `__N__`, `__TOTAL_REV__` etc. placeholders
3. Reconstruct the chart JS functions (initOv, initCi, initCa, initTr, initCu, initRi) from a clean copy of the original template
4. Use `execute_code` + `open().write()` (not `write_file`) to write the script due to its large size (~1.4MB+)
5. Avoid f-strings for the template body - use regular string concatenation or `.replace()` to avoid nesting depth issues

## Key Fixes Applied in This Session

These fixes must be preserved in the rebuilt template:

| Fix | Detail |
|-----|--------|
| CDN | `cdn.jsdelivr.net/npm/echarts@5.5.0` (not expired pyecharts CDN) |
| Province names | SHORT names ("广东" not "广东省") matching GeoJSON |
| All 34 provinces | Include all provinces, fill missing with 0 |
| Black labels | `label:{show:true,color:'#000',fontSize:11,fontWeight:'bold'}` |
| Map position | Outside `.page` structure, at bottom (before `</body>`) |
| Init timing | Direct init (not in load handler, not in tab-switch callback) |
| GeoJSON | Downloaded at build time from jsDelivr, embedded in HTML |
| </script> tag | Must NOT be omitted - verify tag balance after edit |

## City-to-Province Mapping

See `references/china-province-name-mapping.md` for the complete 60+ city mapping table.
