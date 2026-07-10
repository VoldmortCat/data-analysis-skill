#!/usr/bin/env python3
"""DOCX Report Generator. Usage: python report_docx.py <data.csv> [output.docx]"""

import argparse, os, sys
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
except ImportError:
    print("Need python-docx: pip install python-docx"); sys.exit(1)

def load_data(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".csv":
            try: return pd.read_csv(path, encoding="utf-8")
            except: return pd.read_csv(path, encoding="gb18030")
        elif ext in (".xls",".xlsx"): return pd.read_excel(path)
        elif ext == ".json": return pd.read_json(path)
        elif ext == ".parquet": return pd.read_parquet(path)
        else: raise ValueError(f"Unsupported: {ext}")
    except Exception as e: raise RuntimeError(f"Load failed: {e}")

def auto_clean(df):
    df = df.copy(); df = df.drop_duplicates()
    for col in df.columns:
        if df[col].isnull().sum() == 0: continue
        if df[col].dtype == "object": df[col] = df[col].fillna("Unknown")
        elif df[col].dtype in ["int64","float64"]: df[col] = df[col].fillna(df[col].median())
    return df

def find_col(df, keywords):
    for c in df.columns:
        if any(k in c.lower() for k in keywords): return c
    return None

def make_report(data_path, output_path, img_dir=None):
    print(f"Load: {data_path}")
    df_raw = load_data(data_path)
    print(f"  Raw: {len(df_raw)} rows x {len(df_raw.columns)} cols")
    df = auto_clean(df_raw)
    tmp = img_dir or os.path.join(os.path.dirname(output_path or "."), "_chtmp")
    os.makedirs(tmp, exist_ok=True)
    charts = []
    cat_col = find_col(df, ["cat","category","type","city"])
    if cat_col and df[cat_col].dtype == "object":
        fig,ax = plt.subplots(figsize=(10,5))
        vc = df[cat_col].value_counts()
        vc.plot(kind="bar", ax=ax, color="steelblue", edgecolor="white")
        ax.set_title(f"{cat_col} Distribution")
        for i,v in enumerate(vc.values):
            ax.text(i, v+max(vc.values)*0.01, str(v), ha="center", fontsize=9)
        plt.tight_layout()
        p = os.path.join(tmp,"01_bar.png"); plt.savefig(p,dpi=120); plt.close(); charts.append(p)
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if num_cols:
        n = min(len(num_cols),6); r = (n+2)//3
        fig,axes = plt.subplots(r,min(n,3), figsize=(14,4*r))
        axes = axes.flatten() if n>1 else [axes]
        for i,c in enumerate(num_cols[:n]):
            sns.histplot(df[c].dropna(), kde=True, ax=axes[i], bins=25, color="coral")
            axes[i].set_title(f"{c} Distribution")
        for j in range(i+1,len(axes)): axes[j].set_visible(False)
        plt.tight_layout()
        p = os.path.join(tmp,"02_dist.png"); plt.savefig(p,dpi=120); plt.close(); charts.append(p)
    if len(num_cols)>=2:
        fig,ax = plt.subplots(figsize=(9,7))
        corr = df[num_cols].corr()
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0, square=True, linewidths=0.5, ax=ax)
        ax.set_title("Correlation Heatmap")
        plt.tight_layout()
        p = os.path.join(tmp,"03_corr.png"); plt.savefig(p,dpi=120); plt.close(); charts.append(p)
    print("Building DOCX...")
    doc = Document()
    style = doc.styles["Normal"]; style.font.name="Microsoft YaHei"; style.font.size=Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"),"Microsoft YaHei")
    for _ in range(6): doc.add_paragraph()
    t = doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("Data Analysis Report"); r.bold=True; r.font.size=Pt(28)
    s = doc.add_paragraph(); s.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r = s.add_run(f"Generated: {datetime.now():%Y-%m-%d %H:%M}"); r.font.size=Pt(14)
    s2 = doc.add_paragraph(); s2.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r = s2.add_run(f"Source: {os.path.basename(data_path)}"); r.font.size=Pt(12)
    doc.add_page_break()
    doc.add_heading("1. Overview", level=1)
    ov = pd.DataFrame({"Metric":["Rows","Columns"],"Value":[f"{len(df_raw)} (clean: {len(df)})",str(len(df.columns))]})
    dc = find_col(df,["date","time"])
    if dc:
        try:
            d = pd.to_datetime(df[dc])
            ov.loc[len(ov)]=["Range", f"{d.min():%Y-%m-%d} ~ {d.max():%Y-%m-%d}"]
        except: pass
    tbl = doc.add_table(rows=len(ov)+1, cols=2); tbl.style="Light Grid Accent 1"
    for j,c in enumerate(ov.columns): tbl.rows[0].cells[j].text=c
    for i in range(len(ov)):
        for j in range(2): tbl.rows[i+1].cells[j].text=str(ov.iloc[i,j])
    doc.add_paragraph()
    doc.add_heading("2. Charts", level=1)
    for p in charts:
        if os.path.exists(p):
            doc.add_picture(p, width=Inches(5.5))
            doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph()
    doc.add_paragraph()
    ftr = doc.add_paragraph(); ftr.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r = ftr.add_run("-- Generated by Hermes Agent data-analysis skill --")
    r.font.size=Pt(9)
    doc.save(output_path)
    print(f"DOCX saved: {output_path}")
    import shutil
    if not img_dir: shutil.rmtree(tmp, ignore_errors=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_path"); ap.add_argument("output", nargs="?")
    ap.add_argument("--img-dir")
    a = ap.parse_args()
    if not os.path.exists(a.data_path): print(f"Not found: {a.data_path}"); sys.exit(1)
    out = a.output or os.path.splitext(a.data_path)[0]+"_report.docx"
    make_report(a.data_path, out, a.img_dir)

if __name__ == "__main__": main()
