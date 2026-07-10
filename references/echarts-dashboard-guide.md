# ECharts 交互大屏看板指南

## 方案对比

| 维度 | ECharts 大屏（推荐） | Matplotlib 静态大屏 |
|------|-------------------|-------------------|
| 交互性 | ⭐⭐⭐⭐⭐ Hover/点击/缩放 | ⭐⭐ 无交互 |
| 文件大小 | 8-15 KB | 500KB+（嵌入图片） |
| 部署 | 双击 HTML 即可 | 双击 HTML 即可 |
| 依赖 | 需加载 CDN 或离线 ECharts | 零依赖 |
| 主题定制 | CSS 变量随意换 | 需重新生成图片 |
| 适用场景 | 展示/汇报 | 离线/打印 |

## 赛博朋克主题方案

### 颜色变量

```css
/* 赛博朋克配色 */
--cyan: #00fff7;      /* 霓虹青 — 主色 */
--magenta: #ff00ff;   /* 霓虹紫 — 辅色 */
--green: #00ff88;     /* 霓虹绿 — 正指标 */
--yellow: #ffcc00;    /* 霓虹黄 — 警告 */
--orange: #ff6600;    /* 霓虹橙 — 中风险 */
--red: #ff3366;       /* 霓虹红 — 高风险 */
```

### 核心 CSS 技巧

1. **流光文字**：`background: linear-gradient(90deg, #00fff7, #ff00ff, #00fff7)` + `background-size: 200%` + `animation: shimmer 3s linear infinite`
2. **背景光晕**：`radial-gradient` 多图层叠加
3. **扫描线**：伪元素 `::before` + 绝对定位 + `animation: scan 4s ease-in-out infinite`
4. **KPI 卡片**：`backdrop-filter: blur(10px)` 毛玻璃 + `border: 1px solid rgba(...)` 发光边框
5. **卡片装饰线**：旋转圆锥渐变 `conic-gradient` 旋转动画

### 数据传递方式

**警告**：浏览器 `file://` 协议下，`fetch()` 会被安全策略拦截，图表显示为空白。如果用户要双击 HTML 文件打开，**必须使用数据嵌入方案**（把 JSON 写进 `<script>` 标签）。

推荐方案：使用 `scripts/build_dashboard.py` 生成自包含 HTML。

备选方案（仅适用于 HTTP 服务环境）：ECharts 看板通过 JS 从同目录的 CSV 文件读取数据：

```javascript
fetch('数据_clean.csv')
  .then(r => r.text())
  .then(csv => {
    // 解析 CSV → 渲染 ECharts
  });
```

**注意**：`赛博大屏.html` 和 `数据_clean.csv` 必须在同一目录，且需通过 HTTP 服务打开（如 `python -m http.server 8080`），不能直接双击。

### ECharts 图表类型速查

| 图表类型 | ECharts series.type | 配置要点 |
|---------|-------------------|---------|
| 柱状图 | `bar` | `itemStyle.borderRadius` 圆角柱 |
| 折线图 | `line` | `areaStyle` 填充 + `smooth: true` 曲线 |
| 饼图 | `pie` | `radius: ['35%','65%']` 环形效果 |
| 双轴图 | `bar` + `line` | 两个 `yAxis` 对象，series 各指定 `yAxisIndex` |
| 横向柱状图 | `bar` | `xAxis.type:'value'` + `yAxis.type:'category'` |

### 切换主题

替换 CSS 变量组可快速换肤：

```css
/* 赛博朋克（当前） */
--bg: #0a0a1a;
--accent1: #00fff7;
--accent2: #ff00ff;

/* 极简白 */
--bg: #f5f5f5;
--accent1: #333;
--accent2: #666;

/* 暗夜绿 */
--bg: #0a1a0a;
--accent1: #00ff88;
--accent2: #00cc66;
```
