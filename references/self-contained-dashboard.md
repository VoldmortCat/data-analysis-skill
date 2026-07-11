# 自包含赛博朋克大屏看板 — 构建指南

## 核心模式

生成自包含 HTML 看板 = 数据嵌入 HTML + ECharts 交互图表

## 推荐方式：使用 build_dashboard.py

项目已提供现成的脚本 `scripts/build_dashboard.py`，一步生成：

```bash
python scripts/build_dashboard.py 数据.csv 输出大屏.html
```

该脚本自动完成：加载 CSV → 序列化为 JSON → 嵌入 HTML 模板 → 输出完整大屏文件。

## 为什么要数据嵌入

| 方案 | 能否双击打开 | 文件大小 | 需要网络 |
|------|------------|---------|---------|
| 数据嵌入 HTML | ✅ 直接双击 | 较大 (~400KB/千条) | 仅加载 ECharts CDN |
| fetch CSV | ❌ 不开 HTTP 服务则空白 | 小 | 加载 ECharts CDN |

**核心代码模式**：

```python
import json
from pandas import DataFrame

# 1. 将 DataFrame 转为 JSON
df: DataFrame  # 你的数据
records = []
for _, row in df.iterrows():
    r = {}
    for col in df.columns:
        v = row[col]
        if pd.isna(v): v = None
        elif isinstance(v, (np.integer,)): v = int(v)
        elif isinstance(v, (np.floating,)): v = float(v)
        r[col] = v
    records.append(r)

data_json = json.dumps(records, ensure_ascii=False)

# 2. 嵌入 HTML
html = f'''<!DOCTYPE html>
<html>
<head>
<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
<!-- 对于 file:// 下双击打开的场景，或国内网络环境，推荐下载 echarts.min.js 到同目录后改成 <script src="echarts.min.js"> → 详见 references/echarts-china-map-guide.md -->
</head>
<body>
<script>
const DATA = {data_json};
// 直接用 DATA 渲染图表
</script>
</body>
</html>'''
```

## 赛博朋克主题 CSS 要点

```css
body { background: #0a0a1a; }
/* 渐变标题 - 青蓝到品红 */
.title { background: linear-gradient(90deg,#00fff7,#ff00ff); }
/* KPI 卡片 - 半透明霓虹边框 */
.kpi { border:1px solid rgba(0,255,255,0.2); backdrop-filter:blur(10px); }
/* 扫描线动画 */
.scan { animation: scan 4s infinite; }
@keyframes scan { 0%{top:0} 50%{top:100%} 100%{top:0} }
```

## 标准图表配置（ECharts）

在 ECharts option 中始终设置：
- `backgroundColor: 'transparent'` — 保持暗色背景
- `tooltip.backgroundColor: 'rgba(10,10,30,0.9)'` — 暗色提示框
- `axisLabel.color: 'rgba(0,255,255,0.6)'` — 青色坐标轴
- `animationDuration: 1500` — 入场动画

## 数据结构要求

数据集至少包含以下字段以获得丰富的大屏展示：
- 城市 / 省份 / 城市等级（地图/排行）
- 品类 / 产品名称（品类分析）
- 下单时间（时间序列）
- 实际金额（KPI + 趋势）
- 支付方式（饼图）
- 客户评分（分布图）
- 是否退货（质量分析）
- 会员等级（分层分析）
