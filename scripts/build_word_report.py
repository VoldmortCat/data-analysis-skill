#!/usr/bin/env python3
"""
Word 报告生成器 — 接收 stats.json + analysis.json + 图表，合成最终 Word 文档。
Agent 写的分析段落由本脚本排版到对应章节中。

用法: python build_word_report.py <stats.json> <analysis.json> <图表目录> <输出.docx>
"""

import json, os, sys
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.table import WD_TABLE_ALIGNMENT as TA
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def sh(cell, color):
    s = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(s)


def make_table(doc, headers, rows):
    """Create a styled table."""
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = TA.CENTER
    for j, hd in enumerate(headers):
        c = t.rows[0].cells[j]
        c.text = ""
        p = c.paragraphs[0]
        p.alignment = A.CENTER
        r = p.add_run(hd)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(255, 255, 255)
        r.font.name = "Microsoft YaHei"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        sh(c, "2B579A")
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.rows[i + 1].cells[j]
            c.text = ""
            p = c.paragraphs[0]
            p.alignment = A.CENTER if j > 0 else A.LEFT
            r = p.add_run(str(val))
            r.font.size = Pt(9.5)
            r.font.name = "Microsoft YaHei"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
            if i % 2 == 0:
                sh(c, "F2F6FC")
    doc.add_paragraph()


def add_chart(doc, chart_dir, name):
    """Insert a chart image if it exists."""
    p = os.path.join(chart_dir, name)
    if os.path.exists(p):
        doc.add_picture(p, width=Inches(5.8))
        doc.paragraphs[-1].alignment = A.CENTER
        doc.add_paragraph()


def add_paragraphs(doc, texts, bold_prefix=None):
    """Add one or more analysis paragraphs. Each string in texts is its own paragraph."""
    for text in texts:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0.7)
        p.paragraph_format.space_after = Pt(6)
        if bold_prefix:
            r = p.add_run(bold_prefix)
            r.bold = True
            r.font.size = Pt(10.5)
            r.font.name = "Microsoft YaHei"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        r = p.add_run(text)
        r.font.size = Pt(10.5)
        r.font.name = "Microsoft YaHei"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")


def interleave_charts_and_analysis(doc, chart_dir, chart_names, paragraphs):
    """将图表和分析段落交错排列。图表在前，分析紧跟在对应图表后面。"""
    if not chart_names or not paragraphs:
        return
    n_charts = len(chart_names)
    n_paras = len(paragraphs)
    # 将段落均分给各图表
    for i, chart_name in enumerate(chart_names):
        start = i * n_paras // n_charts
        end = (i + 1) * n_paras // n_charts if i < n_charts - 1 else n_paras
        add_chart(doc, chart_dir, chart_name)
        if start < end:
            for pi in range(start, end):
                p = doc.add_paragraph()
                p.paragraph_format.first_line_indent = Cm(0.7)
                p.paragraph_format.space_after = Pt(6)
                r = p.add_run(paragraphs[pi])
                r.font.size = Pt(10.5)
                r.font.name = "Microsoft YaHei"
                r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    doc.add_paragraph()


def build(stats_path, analysis_path, chart_dir, output_path):
    s = load_json(stats_path)
    a = load_json(analysis_path)
    ov = s["overview"]

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Cm(2.5)

    # ========== COVER ==========
    for _ in range(6):
        doc.add_paragraph()
    t = doc.add_paragraph()
    t.alignment = A.CENTER
    r = t.add_run("销售数据分析报告")
    r.bold = True
    r.font.size = Pt(34)
    r.font.color.rgb = RGBColor(0x1A, 0x3C, 0x6E)
    r.font.name = "Microsoft YaHei"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    doc.add_paragraph()
    t2 = doc.add_paragraph()
    t2.alignment = A.CENTER
    r2 = t2.add_run("Sales Data Analysis Report")
    r2.font.size = Pt(16)
    r2.font.color.rgb = RGBColor(0x66, 0x88, 0xAA)
    doc.add_paragraph()
    t3 = doc.add_paragraph()
    t3.alignment = A.CENTER
    r3 = t3.add_run("—— Agent 智能分析与数据洞察 ——")
    r3.font.size = Pt(12)
    r3.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    doc.add_paragraph()
    doc.add_paragraph()
    for item in [
        f"数据规模：{ov['n']:,} 条交易记录",
        f"时间范围：{ov['date_min']} — {ov['date_max']}",
        f"覆盖范围：{ov['city_count']} 城市 · {ov['category_count']} 品类 · {ov['product_count']} 产品",
        f"报告日期：{datetime.now().strftime('%Y年%m月%d日')}",
    ]:
        p = doc.add_paragraph()
        p.alignment = A.CENTER
        r = p.add_run(item)
        r.font.size = Pt(12)
        r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    doc.add_page_break()

    # ========== EXECUTIVE SUMMARY ==========
    doc.add_heading("报告摘要", level=1)
    add_paragraphs(doc, a.get("executive_summary", []))
    doc.add_page_break()

    # ========== TOC ==========
    doc.add_heading("目  录", level=0)
    for item in [
        "一、核心指标概览", "二、城市销售分析", "三、品类表现分析",
        "四、月度趋势分析", "五、支付方式分析", "六、客户画像分析",
        "七、退货风险分析", "八、相关性分析", "九、总结与建议"
    ]:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_after = Pt(8)
        for run in p.runs:
            run.font.size = Pt(13)
    doc.add_page_break()

    # ========== 1. OVERVIEW ==========
    doc.add_heading("一、核心指标概览", level=1)
    make_table(doc, ["指标", "数值", "说明"], [
        ["总订单量", f"{ov['n']:,} 单", "全年有效订单"],
        ["总营收", f"¥{ov['total_rev_wan']:,.1f} 万元", "实际成交金额"],
        ["客单价", f"¥{ov['avg_order']:,}", "每笔平均金额"],
        ["退货率", f"{ov['return_rate']}%", f"退货 {ov['return_count']} 单"],
        ["评分优良率", f"{ov['star45_pct']}%", f"4-5 星 ({ov['star45_count']} 单)"],
        ["覆盖城市", f"{ov['city_count']} 个", f"{ov['province_count']} 个省份"],
        ["产品品类", f"{ov['category_count']} 个", "电子产品、运动户外、家居、服装、食品、图书"],
        ["商品数量", f"{ov['product_count']} 个", "24 款 SKU"],
    ])
    add_paragraphs(doc, a.get("overview", []))
    add_chart(doc, chart_dir, "01_top10_cities.png")
    add_chart(doc, chart_dir, "02_category_dual.png")
    doc.add_page_break()

    # ========== 2. CITY ==========
    doc.add_heading("二、城市销售分析", level=1)
    rows = []
    for c in s["city"]["top10"]:
        rows.append([f"#{c['rank']}", c["city"], f"{c['orders']} 单",
                     f"¥{c['revenue_wan']}万", f"{c['share']}%", c["province"]])
    make_table(doc, ["排名", "城市", "订单量", "销售额", "占比", "省份"], rows)
    interleave_charts_and_analysis(doc, chart_dir,
        ["01_top10_cities.png"],
        a.get("city", []))
    # 地理分布分析
    if a.get("city_geo"):
        doc.add_heading("2.1 地理分布分析", level=2)
        add_paragraphs(doc, a.get("city_geo", []))
    doc.add_page_break()

    # ========== 3. CATEGORY ==========
    doc.add_heading("三、品类表现分析", level=1)
    rows = []
    for c in s["category"]["items"]:
        rows.append([c["name"], f"{c['orders']} 单", f"¥{c['revenue_wan']}万",
                     f"{c['share']}%", f"¥{c['avg_price']:,}", f"{c['return_rate']}%"])
    make_table(doc, ["品类", "订单量", "销售额", "营收占比", "均价", "退货率"], rows)
    interleave_charts_and_analysis(doc, chart_dir,
        ["02_category_dual.png", "08_price_boxplot.png"],
        a.get("category", []))
    doc.add_page_break()

    # ========== 4. MONTHLY ==========
    doc.add_heading("四、月度趋势分析", level=1)
    rows = []
    for m in s["monthly"]["items"]:
        mom = f"{m['mom_change']:+.1f}%" if m["mom_change"] else "—"
        rows.append([m["month_label"], f"{m['orders']} 单", f"¥{m['revenue_wan']}万",
                     mom, f"{m['return_rate']}%"])
    make_table(doc, ["月份", "订单量", "销售额", "环比变化", "退货率"], rows)
    interleave_charts_and_analysis(doc, chart_dir,
        ["05_monthly_trend.png"],
        a.get("monthly", []))
    doc.add_page_break()

    # ========== 5. PAYMENT ==========
    doc.add_heading("五、支付方式分析", level=1)
    rows = []
    for p in s["payment"]["items"]:
        note = ""
        if p["method"] == "微信支付":
            note = "社交裂变 + 小程序生态"
        elif p["method"] == "支付宝":
            note = "花呗分期 + 年轻用户"
        elif p["method"] == "银行卡":
            note = "大额支付 + 高端用户"
        rows.append([p["method"], f"{p['count']} 单", f"{p['share']}%", note])
    make_table(doc, ["支付方式", "订单量", "占比", "特征"], rows)
    interleave_charts_and_analysis(doc, chart_dir,
        ["03_payment_pie.png"],
        a.get("payment", []))
    doc.add_page_break()

    # ========== 6. CUSTOMER ==========
    doc.add_heading("六、客户画像分析", level=1)

    doc.add_heading("6.1 会员等级", level=2)
    rows = [[m["level"], f"{m['orders']} 单", f"{m['share']}%",
             f"¥{m['avg_price']:,}", f"¥{m['revenue_wan']}万"]
            for m in s["customer"]["membership"]]
    make_table(doc, ["等级", "订单量", "占比", "客单价", "销售额"], rows)

    doc.add_heading("6.2 性别分布", level=2)
    rows = [[g["gender"], f"{g['orders']} 单", f"{g['share']}%", f"¥{g['avg_spend']:,}"]
            for g in s["customer"]["gender"]]
    make_table(doc, ["性别", "订单量", "占比", "人均消费"], rows)

    doc.add_heading("6.3 年龄分布", level=2)
    rows = [[ag["group"], f"{ag['orders']} 单", f"{ag['share']}%"]
            for ag in s["customer"]["age"]]
    make_table(doc, ["年龄组", "订单量", "占比"], rows)

    doc.add_heading("6.4 评分分析", level=2)
    rows = [[f"{r['stars']}星", f"{r['count']} 单", f"{r['share']}%", r["label"]]
            for r in s["customer"]["rating"]]
    make_table(doc, ["评分", "订单量", "占比", "含义"], rows)
    interleave_charts_and_analysis(doc, chart_dir,
        ["04_rating_dist.png"],
        a.get("customer", []))
    doc.add_page_break()

    # ========== 7. RETURN ==========
    doc.add_heading("七、退货风险分析", level=1)
    rows = []
    for r in s["return"]["by_category"]:
        icon = "🔴" if r["risk"] == "high" else "🟡" if r["risk"] == "watch" else "🟢"
        rows.append([icon, r["name"], f"{r['rate']}%", r["risk"]])
    make_table(doc, ["风险", "品类", "退货率", "等级"], rows)
    interleave_charts_and_analysis(doc, chart_dir,
        ["06_return_analysis.png"],
        a.get("return", []))
    doc.add_page_break()

    # ========== 8. CORRELATION ==========
    doc.add_heading("八、相关性分析", level=1)
    corr = s.get("correlation", {})
    p = doc.add_paragraph()
    r = p.add_run("主要变量 Pearson 相关系数：")
    r.bold = True
    r.font.name = "Microsoft YaHei"
    doc.add_paragraph()
    make_table(doc, ["变量对", "相关系数", "方向", "含义"], [
        ["单价 ↔ 折扣率", f"{corr.get('price_discount', 0):.3f}",
         "正" if corr.get('price_discount', 0) > 0 else "负",
         "几乎为零 → 折扣与价格无关"],
        ["实际金额 ↔ 客户评分", f"{corr.get('amount_rating', 0):.3f}",
         "正", "中等偏强 → 花钱越多越满意"],
        ["数量 ↔ 单价", f"{corr.get('qty_price', 0):.3f}",
         "负", "中等负相关 → 少量高价 or 多量低价"],
    ])
    interleave_charts_and_analysis(doc, chart_dir,
        ["07_correlation_v2.png"],
        a.get("correlation", []))
    doc.add_page_break()

    # ========== 9. RECOMMENDATIONS ==========
    doc.add_heading("九、总结与建议", level=1)
    recs = a.get("recommendations", [])
    for i, rec in enumerate(recs, 1):
        p = doc.add_paragraph()
        r = p.add_run(f"{i}. {rec['title']}")
        r.bold = True
        r.font.size = Pt(11)
        r.font.name = "Microsoft YaHei"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        p2 = doc.add_paragraph()
        p2.paragraph_format.first_line_indent = Cm(0.7)
        r2 = p2.add_run(rec["detail"])
        r2.font.size = Pt(10.5)
        r2.font.name = "Microsoft YaHei"
        r2._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        doc.add_paragraph()

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = A.CENTER
    r = p.add_run("— 报告完 —")
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
    r.font.name = "Microsoft YaHei"

    doc.save(output_path)
    print(f"✅ Word 报告: {output_path} ({os.path.getsize(output_path) // 1024} KB)")


def main():
    if len(sys.argv) < 5:
        print("用法: python build_word_report.py <stats.json> <analysis.json> <图表目录> <输出.docx>")
        sys.exit(1)
    build(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])


if __name__ == "__main__":
    main()
