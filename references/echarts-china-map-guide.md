# ECharts 中国地图渲染指南（2026年7月最终版）

## 核心架构

```
生成时（Python）          运行时（浏览器）
───────────              ───────────
pandas 算省份数据         ECharts CDN 脚本标签 ✅
  ↓                      GeoJSON 内嵌 HTML ✅
硬编码写入 HTML           数据硬编码在 series.data ✅
（不搞 C2P 运行时计算）    直接 init，无 load handler ✅
```

## 铁律（违反任何一条地图必空白）

1. **省份名用短名** — GeoJSON 的 `properties.name` 是"广东"不是"广东省"。不匹配**没有任何报错**，但省份不着色。
2. **34 省全部填入** — 缺失的省份在图上空白。无数据的填 `0`。
3. **容器不在 `.page` 内** — `display:none → block` + CSS animation 破坏 ECharts 渲染。在页面底部（`.ft` 下方）放独立容器。
4. **直接 init，不用 load handler** — 和普通 ECharts 图表一样，脚本执行到就初始化。
5. **不用本地 ECharts 文件** — `<script src="echarts.min.js">` 在 `file://` 下被 Chrome 拦截。用 CDN HTTPS 链接。
6. **不用 fetch/XHR** — file:// 协议下被 CORS 拦截。
7. **标签用黑色** — 深色背景上 `#e0e6ed` 看不见。

## 为什么不能静默失败

ECharts `registerMap` + `setOption` **完全不报错**——即使省份名不匹配、数据全为 0、容器尺寸为 0，都不抛异常。唯一的诊断方式：
- F12 → Console 输入 `chart.getOption().series[0].data`
- 检查 data 数组的 `name` 是否和 GeoJSON feature 的 `name` 一致

## 快速调试

```javascript
// 在浏览器 Console 执行
var c = document.getElementById('geo-map-container');
console.log(c.offsetWidth, c.offsetHeight);          // 应为 >0
console.log(echarts.getOption().series[0].data);     // 检查数据
console.log(CHINA_GEOJSON.features[0].properties.name); // "台湾"
```

## CDN

| CDN | 状态 |
|-----|------|
| `cdn.jsdelivr.net/npm/echarts@5.5.0` | ✅ 推荐 |
| `assets.pyecharts.org` | ❌ SSL 证书过期（2026-06起） |
