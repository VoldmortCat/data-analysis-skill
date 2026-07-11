#!/usr/bin/env python3
"""
PPT 生成器 — 每页 = 一张图表 + 一段 Agent 分析
读取 stats.json + analysis.json + 图表 PNG → 输出 .pptx

用法: python build_pptx.py <stats.json> <analysis.json> <图表目录> <输出.pptx>
"""

import json, os, sys
from docx import Document  # reuse existing dep
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def add_slide(prs, title, chart_path, analysis_text, layout_idx=1):
    """Add a slide with left chart + right analysis.
    layout_idx: 0=title, 1=content, 8=blank"""
    slide = prs.slides.add_slide(prs.slide_layouts[8])  # blank layout

    # Background: dark navy
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(0x0F, 0x17, 0x29)

    # Title bar
    left = Inches(0.6)
    top = Inches(0.3)
    width = Inches(9.0)
    height = Inches(0.7)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0x6B, 0x6B)
    p.font.name = "Microsoft YaHei"

    # Subtitle line
    top2 = Inches(1.0)
    line = slide.shapes.add_shape(
        1,  # MSO_SHAPE.RECTANGLE
        Inches(0.6), top2, Inches(8.8), Pt(2)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xFF, 0x6B, 0x6B)
    line.line.fill.background()

    # Chart image (left half)
    if os.path.exists(chart_path):
        slide.shapes.add_picture(
            chart_path,
            Inches(0.5), Inches(1.3),
            Inches(4.8), Inches(4.5)
        )

    # Analysis text (right half)
    txBox2 = slide.shapes.add_textbox(
        Inches(5.6), Inches(1.3),
        Inches(4.5), Inches(4.5)
    )
    tf2 = txBox2.text_frame
    tf2.word_wrap = True

    # Split analysis into paragraphs
    paragraphs = [p.strip() for p in analysis_text.split("\n") if p.strip()]
    if not paragraphs:
        paragraphs = [analysis_text]

    for i, para_text in enumerate(paragraphs):
        if i == 0:
            p = tf2.paragraphs[0]
        else:
            p = tf2.add_paragraph()
        p.text = para_text
        p.font.size = Pt(11)
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p.font.name = "Microsoft YaHei"
        p.space_after = Pt(8)
        p.alignment = PP_ALIGN.LEFT

    # Slide number
    slide_num = len(prs.slides)
    txBox3 = slide.shapes.add_textbox(Inches(8.5), Inches(6.8), Inches(1.5), Inches(0.4))
    tf3 = txBox3.text_frame
    p3 = tf3.paragraphs[0]
    p3.text = f"0{slide_num}" if slide_num < 10 else str(slide_num)
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(0x48, 0xDB, 0xFB)
    p3.font.bold = True
    p3.alignment = PP_ALIGN.RIGHT


def build(stats_path, analysis_path, chart_dir, output_path):
    s = load_json(stats_path)
    a = load_json(analysis_path)
    ov = s["overview"]

    prs = Presentation()
    prs.slide_width = Inches(10.67)
    prs.slide_height = Inches(7.5)

    # ====== COVER SLIDE ======
    slide = prs.slides.add_slide(prs.slide_layouts[8])
    bg = slide.background; fill = bg.fill; fill.solid()
    fill.fore_color.rgb = RGBColor(0x0A, 0x0E, 0x17)

    # Title
    txBox = slide.shapes.add_textbox(Inches(1), Inches(2.0), Inches(8.67), Inches(1.5))
    tf = txBox.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "销售数据分析报告"
    p.font.size = Pt(44); p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0x6B, 0x6B); p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER

    # Subtitle
    txBox2 = slide.shapes.add_textbox(Inches(1), Inches(3.8), Inches(8.67), Inches(1))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = f"{ov['n']:,} 条交易  ·  ¥{ov['total_rev_wan']}万营收  ·  {ov['category_count']}品类  ·  {ov['city_count']}城市"
    p2.font.size = Pt(16); p2.font.color.rgb = RGBColor(0x48, 0xDB, 0xFB)
    p2.font.name = "Microsoft YaHei"; p2.alignment = PP_ALIGN.CENTER

    # Date
    txBox3 = slide.shapes.add_textbox(Inches(1), Inches(5.2), Inches(8.67), Inches(0.6))
    tf3 = txBox3.text_frame
    p3 = tf3.paragraphs[0]
    p3.text = f"{ov['date_min']} — {ov['date_max']}  |  Agent 智能分析"
    p3.font.size = Pt(12); p3.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    p3.font.name = "Microsoft YaHei"; p3.alignment = PP_ALIGN.CENTER

    # ====== KPI SLIDE ======
    kpi_text = "\n".join([
        f"📦 总订单量：{ov['n']:,} 单",
        f"💰 总营收：¥{ov['total_rev_wan']} 万元",
        f"🧾 客单价：¥{ov['avg_order']:,} 元",
        f"🔄 退货率：{ov['return_rate']}%（{ov['return_count']} 单）",
        f"⭐ 好评率：{ov['star45_pct']}%（4-5 星）",
        f"🏙️ 覆盖：{ov['city_count']} 城市 · {ov['category_count']} 品类 · {ov['product_count']} 产品",
    ])
    add_slide(prs, "📊 核心指标概览", os.path.join(chart_dir, "01_top10_cities.png"), kpi_text)

    # ====== CONTENT SLIDES ======
    # Map each analysis section to a chart
    slides_config = [
        ("🏙️ 城市销售分析", "01_top10_cities.png", a.get("city", [])),
        ("📦 品类表现分析", "02_category_dual.png", a.get("category", [])),
        ("📈 月度趋势分析", "05_monthly_trend.png", a.get("monthly", [])),
        ("💳 支付方式分析", "03_payment_pie.png", a.get("payment", [])),
        ("👥 客户画像分析", "04_rating_dist.png", a.get("customer", [])),
        ("⚠️ 退货风险分析", "06_return_analysis.png", a.get("return", [])),
        ("🔗 相关性分析", "07_correlation_v2.png", a.get("correlation", [])),
    ]

    for title, chart, paragraphs in slides_config:
        text = "\n".join(paragraphs[:4]) if paragraphs else ""
        add_slide(prs, title, os.path.join(chart_dir, chart), text)

    # ====== RECOMMENDATIONS SLIDE ======
    recs = a.get("recommendations", [])
    rec_text = ""
    for i, rec in enumerate(recs, 1):
        rec_text += f"{i}. {rec['title']}\n"
        rec_text += f"   {rec['detail'][:120]}…\n\n"
    add_slide(prs, "💡 总结与建议", os.path.join(chart_dir, "07_correlation_v2.png"), rec_text)

    # ====== END SLIDE ======
    slide = prs.slides.add_slide(prs.slide_layouts[8])
    bg = slide.background; fill = bg.fill; fill.solid()
    fill.fore_color.rgb = RGBColor(0x0A, 0x0E, 0x17)
    txBox = slide.shapes.add_textbox(Inches(1), Inches(2.8), Inches(8.67), Inches(1.5))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = "Thank You"
    p.font.size = Pt(48); p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0x9F, 0xF3); p.font.name = "Microsoft YaHei"
    p.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph()
    p2.text = "由 Hermes Agent 自动生成"
    p2.font.size = Pt(18); p2.font.color.rgb = RGBColor(0x48, 0xDB, 0xFB)
    p2.alignment = PP_ALIGN.CENTER

    prs.save(output_path)
    print(f"✅ PPT 已生成: {output_path} ({os.path.getsize(output_path) // 1024} KB)")
    print(f"   共 {len(prs.slides)} 页（封面 + KPI + 7张分析 + 建议 + 尾页）")


def main():
    if len(sys.argv) < 5:
        print("用法: python build_pptx.py <stats.json> <analysis.json> <图表目录> <输出.pptx>")
        sys.exit(1)
    build(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])


if __name__ == "__main__":
    main()
