---
name: data-analysis
description: "全自动数据分析工具链 — 加载、清洗、EDA、可视化、统计分析和专业报告输出（MD/DOCX/HTML/大屏看板）"
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [data-analysis, pandas, visualization, statistics, python, EDA, report-generation, docx]
    related_skills: [jupyter-live-kernel]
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

### 执行顺序建议

1. 先用 `auto_analysis.py` 快速跑全流程
2. 根据需要再补 `report_docx.py` 生成 Word
3. 或 `report_html.py` / `dashboard_html.py` 生成可视化看板

## 工作流程

### 安装依赖

```bash
pip install pandas numpy matplotlib seaborn scipy scikit-learn python-docx lxml
```

### 运行分析

```python
from scripts.auto_analysis import run_analysis

run_analysis(
    data_path="数据.csv",
    output_dir="./报告输出",
    generate_docx=True,
    generate_html=True
)
```

## 常见错误

| 错误 | 解决 |
|------|------|
| UnicodeDecodeError | 加 encoding=gb18030 |
| 中文变方块 | plt.rcParams[font.sans-serif] = [SimHei, ...] |
| DOCX 中文方框 | run.element.rPr.rFonts.set(qn(w:eastAsia), Microsoft YaHei) |
| `/tmp/` 不存在（Windows/WSL） | 用 `tempfile.gettempdir()` 或写绝对路径如 `C:\\Users\\用户名\\...` |
| Windows Python 读不到 WSL 路径 | 用 Windows 路径格式 `C:\\...`，不要用 `/mnt/c/...` |
| ModuleNotFoundError | `pip install pandas matplotlib seaborn scipy python-docx` |
| OSError: cannot save into non-existent directory | 先 `os.makedirs(dir, exist_ok=True)` |

## 路径注意事项（Windows/WSL 环境）

Hermes 在 WSL 下运行时，**Windows Python 和 WSL bash 的路径不互通**：

- `mkdir -p /mnt/c/...` 在 WSL 侧创建，但 Windows Python 无法直接写 `/mnt/c/...`
- 始终用 `C:\\Users\\xxx\\...` 格式传给 Python 脚本
- `/tmp/` 在 Windows Python 下不存在 → 用 `tempfile.gettempdir()` 或写显式路径
- 输出目录：`C:\\Users\\{用户}\\AppData\\Local\\hermes\\cache\\` 是安全的
