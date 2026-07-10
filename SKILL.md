---
name: data-analysis
description: "全自动数据分析工具链 — 加载、清洗、EDA、可视化、统计分析和专业报告输出（MD/DOCX/HTML/大屏看板）"
version: 3.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [data-analysis, pandas, visualization, statistics, python, EDA, report-generation, docx, agent-analysis]
    related_skills: [powerpoint, email, notion, cronjob, airtable, maps, web-tools-guide, ocr-and-documents]
---

# 全自动数据分析技能

## 概述

用于对数据集进行系统化的探索性数据分析（EDA）、数据清洗、可视化、统计分析及专业报告生成。

## 重要：分析完成后必须告知用户输出位置

**每次分析完成后，必须明确告知用户输出文件的位置**（路径 + 文件名），并说明每个文件的内容。不要只说"已经保存好了"。

## 输出格式

本技能支持 4 种输出格式，分析结束后检查 `${output_dir}` 目录：

| 格式 | 文件后缀 | 说明 |
|------|---------|------|
| 📄 Markdown | `.md` | 结构化文本报告，含表格和图表引用 |
| 📝 Word | `.docx` | 带嵌入式图表的 Word 文档（需 python-docx） |
| 🌐 HTML | `.html` | 大图展示报告，点击可全屏查看图表 |
| 📊 Dashboard | `.html` | ECharts 炫酷看板（自动轮播 + 数字动画） |

### 告知用户的格式示例

```
✅ 分析完成！结果文件：
  📄 数据分析报告.md     — 结构化文本报告
  📝 销售分析报告.docx    — Word 文档（含嵌入式图表）
  🌐 report.html          — HTML 大图报告（点击图表可放大）
  📊 dashboard.html       — ECharts 炫酷数据看板
```

## 脚本资源

### scripts/auto_analysis.py — 一键全自动分析

传入数据文件路径（CSV / Excel / JSON / Parquet），自动完成加载、清洗、EDA、可视化、报告全流程。

```bash
pip install pandas numpy matplotlib seaborn scipy scikit-learn python-docx
python scripts/auto_analysis.py 数据.csv --docx
python scripts/auto_analysis.py 数据.xlsx --dashboard
```

### scripts/report_docx.py — DOCX 报告

生成嵌入式图表的 Word 文档，含封面、统计表格、可视化图表。

```bash
pip install python-docx
python scripts/report_docx.py 数据.csv 输出报告.docx
python scripts/report_docx.py 数据.xlsx 分析报告.docx
```

### scripts/report_html.py — HTML 大图报告

将分析结果输出为 HTML 文件，图表大图展示、点击可全屏放大，零依赖。

```bash
python scripts/report_html.py 数据.csv 报告.html
```

### scripts/dashboard_html.py — 大屏数据看板

生成 ECharts 炫酷可视化看板（柱状图、折线图、饼图、雷达图 + 数字动画 + 自动轮播）。

```bash
python scripts/dashboard_html.py 数据.csv 输出目录/
```

### scripts/build_multipage_dashboard.py — 多模块分页赛博大屏

生成 **6 个标签页** 的赛博朋克交互看板（14+ 图表），数据嵌入 HTML，双击即用。**模板固定，每次只需换 CSV 数据。**

```bash
python scripts/build_multipage_dashboard.py 数据.csv 赛博大屏.html
```

| 标签页 | 内容 |
|--------|------|
| 📊 总览 | KPI 卡片 + 月度柱状图 + 每日订单走势 |
| 🏙️ 城市分析 | Top10 排行 + 气泡图 + 散点矩阵 |
| 📦 品类分析 | 双轴对比 + 环形图 + 箱线图 |
| 📈 趋势分析 | 月度双轴趋势 + 支付占比 + 支付趋势堆叠 |
| 👥 客户画像 | 评分 1-5 星 + 会员等级 + 性别 + 年龄×品类 |
| ⚠️ 退货风险 | 品类退货率 + 月度退货趋势 + 相关性热力图 |

### 全部输出管线（完整流程）

分析一个数据集时，按此顺序执行以获得所有输出：

```bash
# 0. 【关键】如果已有旧图表/报告在输出目录，说明依赖已装好，跳过 pip install
#    不要每次分析都重新装依赖——用户已经配好环境了，装依赖是浪费且烦人

# 1. 生成 8 张标准图表（用 execute_code + Python 生成，然后嵌入各报告）
#    参见上方「图表管线」章节

# 2. 生成完整 Word 报告（8章节 + 封面目录 + 嵌入式图表）
#    用 execute_code 手写（版面控制更好），不推荐 report_docx.py（太简陋）

# 3. 生成多页赛博大屏（6页 + 14图表，数据嵌入，双击即用）
python scripts/build_multipage_dashboard.py 数据.csv 赛博大屏.html

# 4. 生成 MD 报告（内容自动计算，不需要 f-string 写！用普通字符串）
#    用 execute_code + Python 原生字符串，避免 f-string 的 ![...]() 语法冲突

# 5. 确认所有文件在输出目录，告知用户
```

### 执行顺序建议

1. **先检查依赖** — 如果输出目录已有旧图表/报告，跳过 `pip install`。用户已经配好环境了，重复装依赖是浪费时间。
2. **数据量不够时先生成测试数据** — `generate_test_data.py 5000` 比 1000 好得多，图表更饱满。
3. 生成 8 张标准图表（用 `execute_code`，不要用 `terminal` — Windows bash 经常 cd 失败）
4. 生成 Word 报告（用 `execute_code` 手写完整格式，不要用 `report_docx.py` — 那个只出基础图表）
5. 生成多页赛博大屏：`python scripts/build_multipage_dashboard.py 数据.csv 赛博大屏.html`
6. 生成 MD 报告
7. 告知用户所有文件位置

### scripts/generate_test_data.py — 测试数据生成

生成 16 列 × 约 1000 行的综合性销售数据集（含城市省份等级、会员折扣体系、24种子品类、季节性模式等）。

```bash
python scripts/generate_test_data.py 2000 数据.csv
```

### scripts/build_dashboard.py — 自包含赛博朋克大屏生成器

生成数据内嵌的 HTML 大屏看板（**无需 fetch CSV，双击即用**）。数据直接嵌入 HTML 中，适用于 `file://` 协议：

```bash
python scripts/build_dashboard.py 数据.csv 赛博大屏.html
```

这个脚本生成的看板包含：
- 4 个 KPI 指标卡（总订单/总营收/均价/退货率）
- 6 个 ECharts 交互图表（城市排行/品类营收/月度趋势/支付方式/双轴对比/评分分布）
- 赛博朋克霓虹主题（暗色背景 + 流光字体 + 渐变色）
- 所有图表 hover 交互 + 入场动画

### 参考文件

| 文件 | 说明 |
|------|------|
| `references/self-contained-dashboard.md` | 自包含 HTML 大屏看板构建指南（数据嵌入 + ECharts 赛博朋克主题） |
| `references/echarts-dashboard-guide.md` | ECharts 交互大屏的配色、样式、图表配置详细说明 |
| `references/multi-page-dashboard.md` | **多模块分页大屏**：标签页导航、6页14+图表、分类完整性、配色方案 |
| `references/data-generation-spec.md` | 测试数据集列规范、生成参数、各字段含义 |

## 核心架构：Agent 写分析（两段式管线）

**这是本 skill 的核心升级。分析文字由 Agent 用自己的判断力生成，不是模板填充。**

```
CSV 数据
    │
    ▼
┌─ compute_stats.py ───────┐  纯计算，零文字
│  输出 stats.json          │
└──────────────────────────┘
    │
    ▼
┌─ Agent（LLM）─────────────┐  读 stats.json
│  用自己的判断力写分析       │  每段从数据中"读"出洞察
│  输出 analysis.json        │  不是 f"品类占 {share}%"
└──────────────────────────┘
    │
    ▼
┌─ build_word_report.py ────┐  stats + analysis + 图表
│  输出 完整 Word 报告        │  → 最终文档
└──────────────────────────┘
```

### 脚本清单

| 脚本 | 输入 | 输出 | 作用 |
|------|------|------|------|
| `compute_stats.py` | CSV | stats.json | 纯计算，所有统计指标 |
| `build_word_report.py` | stats.json + analysis.json + 图表 | 报告.docx | 合成最终 Word |
| `build_multipage_dashboard.py` | CSV | 赛博大屏.html | 6 页 ECharts 看板 |
| `generate_test_data.py` | — | CSV | 生成 24 产品 × 16 城市测试数据 |

### 完整执行流程

```bash
# 0. 检查依赖（已有旧输出 → 跳过 pip install）

# 1. 数据不足时先扩量
python scripts/generate_test_data.py 5000 数据.csv

# 2. 计算统计指标
python scripts/compute_stats.py 数据.csv stats.json

# 3. Agent 读 stats.json → 用自己的判断力写 analysis.json
#    （这是 Agent 的活，不是 Python 脚本的活）

# 4. 生成 8 张图表（用 execute_code + Matplotlib）

# 5. 拼装 Word 报告
python scripts/build_word_report.py stats.json analysis.json ./图表/ 报告.docx

# 6. 生成大屏
python scripts/build_multipage_dashboard.py 数据.csv 赛博大屏.html
```

### 与旧版模板填充模式的区别

旧版 `report_docx.py`：Python f-string 把数字填入固定句子。如 `f"电子产品占 {share}%"`。
新版 `build_word_report.py`：Agent 读 stats.json 后写自然语言分析，如「电子产品 20% 订单撬动 45% 营收，但仅 5 个 SKU，单品风险过高」。

**Agent 写分析时要从数据中"读"出洞察，不是复述数字。** 例如看到「会员等级越高客单价越低」不要只说这个事实，要分析原因（折扣机制设计导致）、提建议（算清让利 vs 复购的账）。

## 图表管线（8 类标准图表）

分析时至少生成以下 8 类图表，覆盖数据的不同维度。**用户明确要求"更多图表"时，优先展示多种类型而非单一类型多次**。

### 数据量要求

图表效果取决于数据量和多样性。少于 1000 条数据时图表会显得空洞（柱状图只能看到几根柱子、箱线图无异常值、热力图缺乏变化）。**推荐数据量**：

| 场景 | 最低行数 | 推荐行数 | 理由 |
|------|---------|---------|------|
| 快速测试 | 500 | 1,000 | 验证图表代码能跑 |
| 报告+图表 | 1,000 | 3,000 | 图表有一定辨识度 |
| 大屏看板展示 | 2,000 | **5,000+** | 品类/城市/趋势图饱满有层次 |

生成测试数据建议用 `scripts/generate_test_data.py 5000 数据.csv` 而不是默认的 1000。数据多样性（品类数 × 城市数 × 支付方式数）和行数同等重要——行数多但品类只有 2 个，图表一样会单调。

| # | 图表名称 | 类型 | 分析维度 | 文件命名 |
|---|---------|------|---------|---------|
| 1 | **Top N 城市/品类排行** | 水平柱状图 | 按订单量/销售额排名 | `01_top10_{dim}.png` |
| 2 | **双轴对比图** | 柱状图+折线图双轴 | 品类订单量 vs 销售额 | `02_{dim}_dual.png` |
| 3 | **饼图 + 环形图** | 饼图+环形图并排 | 支付方式/品类占比 | `03_{dim}_pie.png` |
| 4 | **评分/数值分布** | 柱状图 | 1-5 星各档数量或数值分布 | `04_{dim}_dist.png` |
| 5 | **时间序列趋势** | 填充面积折线图 | 日/周/月度指标变化 | `05_{dim}_trend.png` |
| 6 | **退货/异常分析** | 横向柱状图+折线图 | 分组对比 + 时序趋势 | `06_{dim}_analysis.png` |
| 7 | **相关性热力图** | 热力图（半矩阵） | 数值变量相关性 | `07_{dim}_corr.png` |
| 8 | **分组箱线图** | 箱线图 | 各品类价格/数量分布 | `08_{dim}_boxplot.png` |

**不要只出 1-2 种图就结束** — 8 张图从不同角度展示数据，用户期待看到丰富的可视化内容。

### 可选扩展图表

根据数据特征可选择增加：

- **散点矩阵图**（`pairplot`）— 多变量关系一览
- **雷达图**（品类综合评分）— 各维度对比
- **词云图** — 文本类字段高频词
- **地理分布图** — 有城市/坐标时使用

## 自包含 HTML 看板（数据嵌入模式）

**关键陷阱**：浏览器 `file://` 协议下 `fetch()` **无法读取本地 CSV 文件**。如果直接双击 HTML 打开，所有图表会显示为空白。

**解决方案**：将数据作为 JSON 直接嵌入 HTML 中：

```html
<script>
// 把数据直接写在 HTML 里，不走 fetch
const DATA = [{"订单号":"ORD-10001","客户城市":"北京","品类":"电子产品","实际金额":5999}, ...];
// 然后直接用 DATA 做图表渲染
</script>
```

这样做的优缺点：
| 方案 | 优点 | 缺点 |
|------|------|------|
| ✅ **数据嵌入 HTML** | 双击即用，零依赖，任何浏览器均可打开 | HTML 文件较大（数据多时几百 KB） |
| ❌ **fetch CSV** | HTML 文件小 | ❌ 本地 file:// 打不开，必须起 HTTP 服务 |

### 生成自包含 HTML 的方法

```python
import json
import pandas as pd

df = pd.read_csv("数据.csv")
# 将 DataFrame 转为 JSON 字符串
data_json = json.dumps(df.to_dict(orient="records"), ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html>
<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
<script>
const DATA = {data_json};
// ... 用 DATA 渲染 ECharts 图表 ...
</script>
</html>"""

with open("dashboard.html", "w", encoding="utf-8") as f:
    f.write(html)
```

### 看板风格

本技能默认使用 **赛博朋克霓虹主题**（暗色背景 + 青蓝/品红渐变色 + 扫描线动画）。如需切换风格，替换 HTML 中的 CSS 变量即可。

## 大屏看板：两种方案

### 方案 A：ECharts 交互大屏（推荐用于展示）

生成一个独立的 HTML 文件，所有图表用 ECharts 渲染，数据通过 JS 从 CSV 加载：

```
输出目录/
├── 赛博大屏.html       ← 大屏看板（双击在浏览器打开）
└── 数据_clean.csv      ← 清洗后的数据（大屏需同目录读取）
```

**看板默认风格**：赛博朋克霓虹黑金（暗色背景 + 渐变色标题 + 扫描线动画 + KPI 卡片）
  
替换 CSS 变量可切换主题。大屏通过 ECharts 动态渲染，支持交互（hover 数据、点击缩放、响应式布局）。

```bash
# 生成赛博大屏的方法：手写 HTML + 内嵌 ECharts JS，让浏览器从同目录 CSV 读取数据
# 优点：文件小，交互丰富，零服务端依赖
# 将 赛博大屏.html 和 数据_clean.csv 放在同一目录，双击 HTML 即可查看
```

### 方案 B：Matplotlib 静态大屏（适用于离线/打印）

使用 `scripts/dashboard_html.py` 生成静态图片拼接的看板：

```bash
python scripts/dashboard_html.py 数据.csv 输出目录/
```

## 结果组织规范

**每次分析完成后**：
1. 所有输出文件放在统一目录（如 `cache/data_test/` 或 `桌面/XX分析报告/`）
2. 告知用户每个文件是什么，用表格或列表格式
3. 建议用文件夹打包所有文件给用户

示例告知格式：
```
📁 销售数据分析报告/
├── 📊 01_top10_cities.png     — Top 10 城市排行
├── 📊 02_category_dual.png    — 品类双轴对比
├── ⚡ 赛博大屏.html            — 交互式大屏看板
├── 📝 分析报告.docx            — Word 报告
└── 📄 分析报告.md              — Markdown 报告
```

## 常见错误

| 错误 | 解决 |
|------|------|
| UnicodeDecodeError | 加 encoding=gb18030 |
| 中文变方块 | plt.rcParams[font.sans-serif] = [SimHei, ...] |
| DOCX 中文方框 | run.element.rPr.rFonts.set(qn(w:eastAsia), Microsoft YaHei) |
| `/tmp/` 不存在（Windows/WSL） | 用 `tempfile.gettempdir()` 或写绝对路径如 `C:\\\\Users\\\\用户名\\\\...` |
| Windows Python 读不到 WSL 路径 | 用 Windows 路径格式 `C:\\\\...`，不要用 `/mnt/c/...` |
| ModuleNotFoundError | `pip install pandas matplotlib seaborn scipy python-docx` |
| OSError: cannot save into non-existent directory | 先 `os.makedirs(dir, exist_ok=True)` |
| matplotlib `labels` 参数报错 | 用 seaborn 替代: `sns.boxplot(data=df, x='col', y='col')` → 新版不再支持 `labels=` |
| emoji 在图表标题中显示为方框 | 移除 emoji，改用纯文字标题，或用支持 emoji 的字体替代 |
| execute_code 沙箱无 pandas | 改用 `terminal` + venv 的 Python 执行数据分析脚本 |
| **大屏 HTML 双击打开图表全空白** | ❌ `fetch('data.csv')` 在 `file://` 协议下会被浏览器安全策略拦截。**解决**：改用数据嵌入方案（`scripts/build_dashboard.py`），把 JSON 直接写进 `<script>var DATA = [...]</script>` 中 |
| **bash 变量被解释为绝对路径**（WSL 下） | 在 bash 中定义变量后用 `$VAR` 引用时，可能被错误解析为 `/VAR`（根目录下）。**解决**：不要依赖变量传递路径，直接用完整路径字符串 |
| **`terminal` 在 Windows 下 `cd` 失败**（"No such file or directory"） | bash 无法 cd 到 hermes-agent 目录。**解决**：用 `execute_code` + `subprocess.run()` 调 skill 脚本，不要用 `terminal` |
| **`write_file` 在 Windows 下失败**（bash 引号解析错误） | 用 `execute_code` + Python 原生 `open().write()` 代替 `write_file` |
| **`execute_code` 中 f-string 的 `![` 语法冲突** | `f"""...![...](...)..."""` 中的 `!` 被当作 f-string 转换符。**解决**：用普通字符串 `"""..."""` 代替 f-string |
| **分类变量图表缺少零值档位** | 评分、星级等分类变量可能缺少某些值（如1星为0），但图表仍应显示完整范围（1-5星五档全显示，0值的柱高度为0）。**解决**：硬编码 `[1,2,3,4,5]` 作为 x 轴刻度，用 `.get(r, 0)` 取计数，不要依赖 `.value_counts()` 的自动范围 |
| **ECharts 气泡/散点图所有点同一颜色** | `itemStyle.color` 用了固定的径向渐变（`radial gradient`），导致所有气泡都是同一种颜色，无法从视觉上区分不同城市。**解决**：改为 `itemStyle:{color:function(p){return PAL[p.dataIndex%PAL.length]}}`，用 14 色调色板给每个点分配不同颜色。大屏里所有需要区分数据点的图表（气泡图、散点图）都要用这个模式，不要用固定颜色 |
| **generate_test_data.py 日期全在 1 月 1 日** | 原始代码 `timedelta(hours=..., minutes=...)` 只在一日内变化，导致月度趋势图只有一个点。**解决**：加 `days=random.randint(0,364)` → `timedelta(days=random.randint(0,364), hours=..., minutes=...)`。全年 12 个月的图表才饱满有层次 |

## 路径注意事项（Windows/WSL 环境）

Hermes 在 WSL 下运行时，**Windows Python 和 WSL bash 的路径不互通**：

- `mkdir -p /mnt/c/...` 在 WSL 侧创建，但 Windows Python 无法直接写 `/mnt/c/...`
- 始终用 `C:\\Users\\xxx\\...` 格式传给 Python 脚本
- `/tmp/` 在 Windows Python 下不存在 → 用 `tempfile.gettempdir()` 或写显式路径
- 输出目录：`C:\\Users\\{用户}\\AppData\\Local\\hermes\\cache\\` 是安全的
- 复制文件到桌面：`cp "/mnt/c/Users/{用户}/Desktop/目标文件"`（在 WSL bash 中操作）

### Windows 下执行脚本的推荐方式

**不要用 `terminal` 调 skill 脚本** — bash 经常因为 `cd` 到 hermes-agent 目录失败而报错。改用 `execute_code` + `subprocess.run()`：

```python
import subprocess, sys
r = subprocess.run([sys.executable, "脚本路径.py", "参数1", "参数2"],
                   capture_output=True, text=True, cwd="工作目录", timeout=120)
print(r.stdout)
```

## Skill 编排参考

本 skill 可与其他 skill 组合使用。data-analysis 本身不改动，只在 Procedure 中描述调用关系。

| 扩展 | 加载的 Skill | 触发条件 | 作用 |
|------|-------------|---------|------|
| 定时周报 | `cronjob` | 用户说"每周/每天自动分析" | 调度型——cron 定时触发数据分析 |
| 邮件分发 | `email` | 用户说"发邮件/发给XX" | 分发型——分析完成后自动发送 |
| PPT 演示 | `powerpoint` | 用户说"做 PPT/汇报" | 增强型——1 图 1 分析，左右分栏布局 |
| 云端存档 | `github` / `google-workspace` | 用户说"上传/归档/分享" | 归档型——报告推送到云端 |
| 团队协作 | `airtable` / `notion` | 用户说"同步到看板" | 桥接型——KPI 数据同步到协作平台 |
| 地理增强 | `maps` | 用户说"地图/空间分析" | 增强型——给城市分析加地理维度 |
| 行业对标 | `web-tools-guide` | 用户说"行业对比" | 增强型——搜索行业基准数据 |
| 多格式输入 | `ocr-and-documents` | 输入是 PDF/图片 | 输入型——扩展可接受的数据源格式 |

**调用原则：** data-analysis 不改代码。Agent 读 SKILL.md 后，在合适的时机自动加载对应 skill。被调用的 skill 不知道 data-analysis 的存在——松耦合。

### 寻找外部 Skill：SkillHub 经验

SkillHub（skillhub.cn）是讯飞自建的 SPA 平台，**没有公开 JSON API，无法从命令行抓取 skill 详情**。页面内容通过客户端 JS 动态加载，直接用 `urllib` 或 `curl` 只能拿到 SPA 壳。Skill 本身托管在 GitHub 个人仓库（`github.com/<author>/<skill-name>`），通过 GitHub API 搜索 `skillhub+<关键词>` 比通过 SkillHub 网站找更快。

**如果用户要引入外部 skill：** 先在 GitHub 上搜 `skillhub <skill名>` 找到源码仓库，评估依赖（尤其是系统级依赖如 Tesseract）后再决定。大多数情况，自己写 30 行 Python 比引入不确定质量的外部 skill 更可靠。
