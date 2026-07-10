#!/usr/bin/env python3
"""HTML Report Generator. Usage: python report_html.py <data.csv> [output.html]"""
import argparse, os, sys, base64 as b64, io
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

def load_data(path):
    e = os.path.splitext(path)[1].lower()
    try:
        if e == ".csv":
            try: return pd.read_csv(path, encoding="utf-8")
            except: return pd.read_csv(path, encoding="gb18030")
        elif e in (".xls", ".xlsx"): return pd.read_excel(path)
        elif e == ".json": return pd.read_json(path)
        elif e == ".parquet": return pd.read_parquet(path)
        else: raise ValueError(f"Unsupported: {e}")
    except Exception as e: raise RuntimeError(f"Load failed: {e}")

def clean(df):
    df = df.copy()
    df = df.drop_duplicates()
    for c in df.columns:
        if df[c].isnull().sum() == 0: continue
        if df[c].dtype == "object": df[c] = df[c].fillna("Unknown")
        elif df[c].dtype in ("int64", "float64"): df[c] = df[c].fillna(df[c].median())
    return df

def fcol(df, kw):
    for c in df.columns:
        if any(k in c.lower() for k in kw): return c
    return None

def fig2b64(fig):
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    return b64.b64encode(b.getvalue()).decode()

def build_html(data_path, out):
    print(f"Load: {data_path}")
    raw = load_data(data_path)
    df = clean(raw)
    nc = df.select_dtypes(include=[np.number]).columns.tolist()
    cc = fcol(df, ["cat", "category", "type", "city"])
    imgs = []

    if cc and df[cc].dtype == "object":
        fig, ax = plt.subplots(figsize=(10, 5))
        vc = df[cc].value_counts()
        colors = plt.cm.Set2(np.linspace(0, 1, len(vc)))
        vc.plot(kind="bar", ax=ax, color=colors, edgecolor="white")
        ax.set_title(f"{cc} Distribution")
        for i, v in enumerate(vc.values):
            ax.text(i, v + max(vc.values) * 0.01, str(v), ha="center", fontsize=9)
        plt.tight_layout()
        imgs.append(("Category", fig2b64(fig)))

    if nc:
        n = min(len(nc), 4)
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        axes = axes.flatten()
        for i, c in enumerate(nc[:n]):
            sns.histplot(df[c].dropna(), kde=True, ax=axes[i], bins=25, color="coral")
            axes[i].set_title(c)
        for j in range(i + 1, 4): axes[j].set_visible(False)
        plt.tight_layout()
        imgs.append(("Distributions", fig2b64(fig)))

    if len(nc) >= 2:
        fig, ax = plt.subplots(figsize=(9, 7))
        sns.heatmap(df[nc].corr(), annot=True, fmt=".2f", cmap="RdBu_r", center=0,
                    square=True, linewidths=0.5, ax=ax)
        ax.set_title("Correlation")
        plt.tight_layout()
        imgs.append(("Correlation", fig2b64(fig)))

    print("Building HTML...")
    rows = ""
    for t, b in imgs:
        rows += '<div class="card"><h3>' + t + '</h3><img src="data:image/png;base64,' + b + '" onclick="this.classList.toggle(\'fs\')"></div>'

    stats_table = ""
    if nc:
        d = df[nc].describe().round(2)
        stats_table = '<table class="dt"><tr>' + "".join(f"<th>{c}</th>" for c in d.columns) + "</tr>"
        for idx, row in d.iterrows():
            stats_table += "<tr><td><b>" + str(idx) + "</b></td>" + "".join("<td>" + str(v) + "</td>" for v in row) + "</tr>"
        stats_table += "</table>"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    basename = os.path.basename(data_path)
    n_raw = str(len(raw))
    n_df = str(len(df))
    n_cols = str(len(df.columns))
    n_dup = str(raw.duplicated().sum())

    html = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>Data Analysis Report</title>
<style>
body{font-family:-apple-system,BlinkMacSystemFont,Roboto,sans-serif;background:#f0f2f5;margin:0;color:#333}
.hdr{background:linear-gradient(135deg,#1a1a2e,#16213e);color:#fff;padding:40px;text-align:center}
.hdr h1{margin:0 0 10px}
.ct{max-width:1200px;margin:0 auto;padding:20px}
.sec{background:#fff;border-radius:12px;padding:24px;margin:20px 0;box-shadow:0 2px 8px rgba(0,0,0,0.08)}
.sec h2{color:#1a1a2e;border-bottom:2px solid #eee;padding-bottom:8px;margin-top:0}
.sg{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin-bottom:20px}
.sc{background:linear-gradient(135deg,#667eea,#764ba2);color:#fff;padding:20px;border-radius:10px;text-align:center}
.sc .n{font-size:2em;font-weight:bold}
.sc .l{font-size:.85em;opacity:.85}
.cg{display:grid;grid-template-columns:repeat(auto-fit,minmax(450px,1fr));gap:20px}
.card{background:#fafafa;border-radius:8px;padding:16px;text-align:center}
.card h3{margin:0 0 12px;color:#555}
.card img{max-width:100%;border-radius:4px;cursor:zoom-in}
.card img.fs{position:fixed;top:5%;left:5%;width:90%;height:90%;object-fit:contain;z-index:999;background:rgba(0,0,0,0.9);cursor:zoom-out;padding:20px}
.dt{width:100%;border-collapse:collapse;font-size:.9em}
.dt th{background:#1a1a2e;color:#fff;padding:10px 12px;text-align:left}
.dt td{padding:8px 12px;border-bottom:1px solid #eee}
.dt tr:hover{background:#f5f5ff}
.ft{text-align:center;padding:30px;color:#999;font-size:.85em}
</style></head>
<body>
<div class="hdr"><h1>Data Analysis Report</h1><p>""" + now_str + " | " + basename + """</p></div>
<div class="ct">
<div class="sec"><h2>Overview</h2>
<div class="sg">
<div class="sc"><div class="n">""" + n_raw + """</div><div class="l">Raw Rows</div></div>
<div class="sc"><div class="n">""" + n_df + """</div><div class="l">Clean Rows</div></div>
<div class="sc"><div class="n">""" + n_cols + """</div><div class="l">Columns</div></div>
<div class="sc"><div class="n">""" + n_dup + """</div><div class="l">Duplicates</div></div>
</div></div>
<div class="sec"><h2>Statistics</h2>""" + stats_table + """</div>
<div class="sec"><h2>Visualizations</h2><div class="cg">""" + rows + """</div></div>
</div>
<div class="ft">Generated by Hermes Agent data-analysis skill | Click to zoom</div>
<script>
document.querySelectorAll(".card img").forEach(function(i){i.onclick=function(){this.classList.toggle("fs");document.body.style.overflow=this.classList.contains("fs")?"hidden":""}})
</script>
</body>
</html>"""

    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("HTML saved: {} ({} KB)".format(out, os.path.getsize(out) // 1024))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_path")
    ap.add_argument("output", nargs="?")
    a = ap.parse_args()
    if not os.path.exists(a.data_path):
        print("Not found:", a.data_path)
        sys.exit(1)
    out = a.output or os.path.splitext(a.data_path)[0] + "_report.html"
    build_html(a.data_path, out)

if __name__ == "__main__":
    main()
