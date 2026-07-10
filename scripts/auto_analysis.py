#!/usr/bin/env python3
"""
一键全自动数据分析脚本
功能：传入 CSV/Excel/JSON 数据，自动完成加载、清洗、EDA、可视化、分析、报告
用法：python auto_analysis.py <数据文件> [--docx] [--dashboard]
"""

import argparse, os, sys, traceback
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from scipy import stats as scipy_stats

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def load_data(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == '.csv':
            try:
                return pd.read_csv(path, encoding='utf-8')
            except UnicodeDecodeError:
                return pd.read_csv(path, encoding='gb18030')
        elif ext in ('.xls', '.xlsx'):
            return pd.read_excel(path)
        elif ext == '.json':
            return pd.read_json(path)
        elif ext == '.parquet':
            return pd.read_parquet(path)
        else:
            raise ValueError(f"不支持: {ext}")
    except Exception as e:
        raise RuntimeError(f"加载失败: {e}")


def auto_clean(df):
    df = df.copy()
    df = df.drop_duplicates()
    for col in df.columns:
        if df[col].isnull().sum() == 0:
            continue
        if df[col].dtype == 'object':
            df[col] = df[col].fillna('未知')
        elif df[col].dtype in ['int64', 'float64']:
            df[col] = df[col].fillna(df[col].median())
    for col in df.columns:
        if df[col].dtype in ['int64', 'float64']:
            df[col] = df[col].clip(lower=0)
    return df


def plot_all(df, save_dir):
    num_cols = df.select_dtypes(include='number').columns.tolist()
    cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    charts = {}

    if num_cols:
        n = min(len(num_cols), 6)
        fig, axes = plt.subplots(2, 3, figsize=(15, 8))
        axes = axes.flatten()
        for i, col in enumerate(num_cols[:6]):
            sns.histplot(df[col].dropna(), kde=True, ax=axes[i], color='steelblue')
            axes[i].set_title(f'{col}')
        for j in range(i + 1, 6):
            axes[j].set_visible(False)
        plt.tight_layout()
        p = os.path.join(save_dir, 'distribution.png')
        fig.savefig(p, dpi=120, bbox_inches='tight')
        plt.close(fig)
        charts['distribution'] = p

    if cat_cols:
        n = min(len(cat_cols), 3)
        colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#f9ca24']
        fig, axes = plt.subplots(1, n, figsize=(6 * n, 5))
        axes = [axes] if n == 1 else axes
        for i, col in enumerate(cat_cols[:n]):
            vc = df[col].value_counts()
            axes[i].pie(vc.values, labels=vc.index, autopct='%1.1f%%',
                        colors=colors[:len(vc)], startangle=90)
            axes[i].set_title(col)
        plt.tight_layout()
        p = os.path.join(save_dir, 'category_pie.png')
        fig.savefig(p, dpi=120, bbox_inches='tight')
        plt.close(fig)
        charts['pie'] = p

    if len(num_cols) >= 2:
        fig, ax = plt.subplots(figsize=(9, 7))
        sns.heatmap(df[num_cols].corr(), annot=True, fmt='.2f', cmap='RdBu_r',
                    center=0, square=True, linewidths=0.5, ax=ax)
        ax.set_title('相关性热力图')
        plt.tight_layout()
        p = os.path.join(save_dir, 'correlation.png')
        fig.savefig(p, dpi=120, bbox_inches='tight')
        plt.close(fig)
        charts['correlation'] = p

    return charts


def run_analysis(data_path, output_dir=None, generate_docx=False,
                 generate_html=True, generate_dashboard=False):
    if output_dir is None:
        output_dir = os.path.join(
            os.path.expanduser("~/Desktop"),
            f"data_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    os.makedirs(output_dir, exist_ok=True)
    charts_dir = os.path.join(output_dir, "charts")
    os.makedirs(charts_dir, exist_ok=True)

    print(f"Analyzing: {data_path}")
    print(f"Output to: {output_dir}")

    df = load_data(data_path)
    for col in df.columns:
        if any(k in col.lower() for k in ['date', 'time', '日期', '时间']):
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except Exception:
                pass

    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} cols")
    print(f"Missing: {df.isnull().sum().sum()}")

    df_clean = auto_clean(df)
    print(f"Cleaned: {len(df_clean)} rows")

    num_cols = df_clean.select_dtypes(include='number').columns.tolist()
    cat_cols = df_clean.select_dtypes(include=['object', 'category']).columns.tolist()
    print(f"Numeric: {len(num_cols)}, Categorical: {len(cat_cols)}")
    print(df_clean[num_cols].describe().round(2))

    charts = plot_all(df_clean, charts_dir)
    print(f"Charts: {len(charts)}")

    # Statistical tests
    stat_notes = []
    if len(cat_cols) > 0 and len(num_cols) > 0:
        top = df_clean[cat_cols[0]].value_counts().index[:2]
        if len(top) == 2:
            g1 = df_clean[df_clean[cat_cols[0]] == top[0]][num_cols[0]]
            g2 = df_clean[df_clean[cat_cols[0]] == top[1]][num_cols[0]]
            if len(g1) > 1 and len(g2) > 1:
                t, p = scipy_stats.ttest_ind(g1, g2, equal_var=False)
                stat_notes.append(f"t-test({top[0]} vs {top[1]}): t={t:.3f}, p={p:.4f}")
    if len(num_cols) >= 2:
        r, p = scipy_stats.pearsonr(
            df_clean[num_cols[0]].dropna(), df_clean[num_cols[1]].dropna())
        stat_notes.append(f"correlation: r={r:.3f}, p={p:.4f}")

    # MD report
    md = f"# Data Analysis Report\n\n"
    md += f"Source: {data_path}  |  {df.shape[0]} rows x {df.shape[1]} cols\n\n"
    md += "## Preview\n\n"
    md += df_clean.head(10).to_string(index=False) + "\n\n"
    md += "## Statistics\n\n```\n"
    md += df_clean[num_cols].describe().round(2).to_string() + "\n```\n\n"
    md += "## Charts\n\n"
    for name, p in charts.items():
        md += f"![{name}]({p})\n\n"
    md += "## Tests\n\n"
    for n in stat_notes:
        md += f"- {n}\n"

    md_path = os.path.join(output_dir, "report.md")
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(md)
    print(f"MD: {md_path}")

    if generate_docx:
        try:
            from docx import Document
            from docx.shared import Inches
            doc = Document()
            doc.add_heading('Data Analysis Report', 0)
            for name, p in charts.items():
                doc.add_heading(name, 2)
                doc.add_picture(p, width=Inches(5.5))
            docx_path = os.path.join(output_dir, "report.docx")
            doc.save(docx_path)
            print(f"DOCX: {docx_path}")
        except Exception as e:
            print(f"DOCX skipped: {e}")

    if generate_dashboard:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from dashboard_html import generate_dashboard as gd
            gd(data_path, output_dir)
        except Exception as e:
            print(f"Dashboard skipped: {e}")

    print(f"\nDone! All files in: {output_dir}")
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Data analysis tool')
    parser.add_argument('data_path', help='Data file path')
    parser.add_argument('--output', '-o', help='Output directory')
    parser.add_argument('--docx', action='store_true', help='Generate DOCX')
    parser.add_argument('--dashboard', action='store_true', help='Generate dashboard')
    parser.add_argument('--no-html', action='store_true', help='Skip HTML report')
    args = parser.parse_args()
    run_analysis(args.data_path, args.output, args.docx,
                 not args.no_html, args.dashboard)
