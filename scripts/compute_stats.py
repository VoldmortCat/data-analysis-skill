#!/usr/bin/env python3
"""
统计指标计算器 — 读取 CSV，输出结构化 stats.json
纯 Python 计算，不生成任何报告文字。

用法: python compute_stats.py <数据.csv> <输出.json>
"""

import json, sys, os
import pandas as pd
import numpy as np


def compute(data_path, output_path):
    df = pd.read_csv(data_path)
    df["下单时间"] = pd.to_datetime(df["下单时间"], errors="coerce")
    df["月份"] = df["下单时间"].dt.to_period("M").astype(str)
    if "客户评分" in df.columns:
        df["客户评分"] = df["客户评分"].fillna(3).astype(int)
    if "支付方式" in df.columns:
        df["支付方式"] = df["支付方式"].fillna("未知")
    if "客户城市" in df.columns:
        df["客户城市"] = df["客户城市"].fillna("未知")

    stats = {}
    stats["source"] = os.path.basename(data_path)
    stats["generated_at"] = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")

    n = len(df)
    total_rev = float(df["实际金额"].sum())
    avg_order = float(df["实际金额"].mean())
    return_rate = float(df["是否退货"].mean() * 100)
    return_count = int(df["是否退货"].sum())

    # ====== Overview ======
    star45 = int((df["客户评分"].isin([4, 5])).sum())
    star45_pct = round(star45 / n * 100, 1)
    star5 = int((df["客户评分"] == 5).sum())
    star5_pct = round(star5 / n * 100, 1)
    has_1star = bool((df["客户评分"] == 1).sum() > 0)

    stats["overview"] = {
        "n": n,
        "total_rev_wan": round(total_rev / 10000, 1),
        "total_rev_yuan": int(total_rev),
        "avg_order": int(avg_order),
        "return_rate": round(return_rate, 1),
        "return_count": return_count,
        "star45_pct": star45_pct,
        "star45_count": star45,
        "star5_pct": star5_pct,
        "has_1star": has_1star,
        "city_count": int(df["客户城市"].nunique()),
        "province_count": int(df["省份"].nunique()),
        "category_count": int(df["品类"].nunique()),
        "product_count": int(df["产品名称"].nunique()),
        "payment_count": int(df["支付方式"].nunique()),
        "date_min": df["下单时间"].min().strftime("%Y-%m-%d") if not df["下单时间"].isna().all() else "",
        "date_max": df["下单时间"].max().strftime("%Y-%m-%d") if not df["下单时间"].isna().all() else "",
        "months_count": df["下单时间"].dt.month.nunique(),
    }

    # ====== City ======
    cd = df.groupby("客户城市").agg(订单量=("订单号", "count"), 销售额=("实际金额", "sum")).sort_values("订单量", ascending=False)
    cd["销售额万"] = (cd["销售额"] / 10000).round(1)
    total_city_rev = float(cd["销售额"].sum())
    top3_share = round(float(cd.head(3)["销售额"].sum()) / total_city_rev * 100, 1)
    tier1_share = round(int(df[df["城市等级"] <= 1]["订单号"].count()) / n * 100, 1)

    top10 = []
    for i, (city, row) in enumerate(cd.head(10).iterrows(), 1):
        prov = str(df[df["客户城市"] == city]["省份"].iloc[0])
        top10.append({
            "rank": i, "city": city, "province": prov,
            "orders": int(row["订单量"]),
            "revenue_wan": float(row["销售额万"]),
            "share": round(float(row["销售额"]) / total_city_rev * 100, 1)
        })

    stats["city"] = {
        "top10": top10,
        "top3_cities": [t["city"] for t in top10[:3]],
        "top3_share": top3_share,
        "tier1_share": tier1_share,
        "total_cities": len(cd),
    }

    # ====== Category ======
    cs = df.groupby("品类").agg(订单量=("订单号", "count"), 销售额=("实际金额", "sum"),
                                 退货率=("是否退货", "mean"), 均价=("实际金额", "mean")).sort_values("销售额", ascending=False)
    cs["退货率%"] = (cs["退货率"] * 100).round(1)
    cs["均价"] = cs["均价"].round(0).astype(int)
    cat_gap = round(float(cs["销售额"].max() / cs["销售额"].min()), 1)

    cat_items = []
    for cat, row in cs.iterrows():
        cat_items.append({
            "name": cat,
            "orders": int(row["订单量"]),
            "revenue_wan": round(float(row["销售额"]) / 10000, 1),
            "share": round(float(row["销售额"]) / total_rev * 100, 1),
            "avg_price": int(row["均价"]),
            "return_rate": float(row["退货率%"]),
        })

    stats["category"] = {
        "items": cat_items,
        "top_cat": cat_items[0]["name"],
        "top_cat_share": cat_items[0]["share"],
        "top_cat_rev_wan": cat_items[0]["revenue_wan"],
        "cat_gap": cat_gap,
        "highest_avg_name": max(cat_items, key=lambda x: x["avg_price"])["name"],
        "highest_avg_price": max(cat_items, key=lambda x: x["avg_price"])["avg_price"],
        "lowest_avg_name": min(cat_items, key=lambda x: x["avg_price"])["name"],
        "lowest_avg_price": min(cat_items, key=lambda x: x["avg_price"])["avg_price"],
        "count": len(cat_items),
    }

    # ====== Monthly ======
    mo = df.groupby("月份").agg(订单量=("订单号", "count"), 销售额=("实际金额", "sum"), 退货率=("是否退货", "mean"))
    mo["销售额万"] = (mo["销售额"] / 10000).round(1)
    mo["退货率%"] = (mo["退货率"] * 100).round(1)

    monthly_items = []
    for i, (m, row) in enumerate(mo.iterrows()):
        prev = mo["销售额万"].iloc[i - 1] if i > 0 else None
        mom = round((row["销售额万"] / prev - 1) * 100, 1) if prev else None
        monthly_items.append({
            "month": m, "month_label": f'{m[-2:]}月',
            "orders": int(row["订单量"]),
            "revenue_wan": float(row["销售额万"]),
            "mom_change": mom,
            "return_rate": float(row["退货率%"]),
        })

    pk_item = max(monthly_items, key=lambda x: x["revenue_wan"])
    lo_item = min(monthly_items, key=lambda x: x["revenue_wan"])
    h1_rev = round(float(mo[mo.index < "2024-07"]["销售额"].sum()) / 10000, 1)
    h2_rev = round(float(mo[mo.index >= "2024-07"]["销售额"].sum()) / 10000, 1)
    h2_growth = round((h2_rev / h1_rev - 1) * 100, 0) if h1_rev > 0 else 0

    stats["monthly"] = {
        "items": monthly_items,
        "peak_month": pk_item["month_label"],
        "peak_rev_wan": pk_item["revenue_wan"],
        "trough_month": lo_item["month_label"],
        "trough_rev_wan": lo_item["revenue_wan"],
        "peak_trough_gap": round((pk_item["revenue_wan"] / lo_item["revenue_wan"] - 1) * 100, 0),
        "h1_rev_wan": h1_rev,
        "h2_rev_wan": h2_rev,
        "h2_growth": h2_growth,
        "count": len(monthly_items),
    }

    # ====== Payment ======
    pay = df["支付方式"].value_counts()
    mobile = int(pay.get("微信支付", 0) + pay.get("支付宝", 0))
    mobile_pct = round(mobile / n * 100, 1)

    pay_items = []
    for method, cnt in pay.items():
        pay_items.append({
            "method": method,
            "count": int(cnt),
            "share": round(cnt / n * 100, 1),
        })

    stats["payment"] = {
        "items": pay_items,
        "mobile_pct": mobile_pct,
        "top_method": pay_items[0]["method"],
        "top_method_pct": pay_items[0]["share"],
        "count": len(pay_items),
    }

    # ====== Customer ======
    mb = df.groupby("会员等级").agg(订单量=("订单号", "count"), 客单价=("实际金额", "mean"), 销售额=("实际金额", "sum"))
    mb["客单价"] = mb["客单价"].round(0).astype(int)

    membership = []
    for lvl, row in mb.iterrows():
        membership.append({
            "level": lvl,
            "orders": int(row["订单量"]),
            "share": round(row["订单量"] / n * 100, 1),
            "avg_price": int(row["客单价"]),
            "revenue_wan": round(float(row["销售额"]) / 10000, 1),
        })

    gd = df.groupby("性别").agg(订单量=("订单号", "count"), 销售额=("实际金额", "sum"))
    gender = []
    for g, row in gd.iterrows():
        gender.append({
            "gender": g,
            "orders": int(row["订单量"]),
            "share": round(row["订单量"] / n * 100, 1),
            "avg_spend": int(row["销售额"] / row["订单量"]),
        })
    male_pct = round(gender[0]["share"] if gender[0]["gender"] == "男" else gender[1]["share"], 1)

    ag = df.groupby("年龄组")["订单号"].count().sort_index()
    core_age = sum(ag.get(g, 0) for g in ["25-34", "35-44"])
    core_age_pct = round(core_age / n * 100, 1)

    age = []
    for grp, cnt in ag.items():
        age.append({"group": grp, "orders": int(cnt), "share": round(cnt / n * 100, 1)})

    rating = []
    for rv in range(1, 6):
        cnt = int((df["客户评分"] == rv).sum())
        rating.append({
            "stars": rv,
            "count": cnt,
            "share": round(cnt / n * 100, 1),
            "label": ["严重不满", "不满", "中性", "满意", "非常满意"][rv - 1],
        })

    stats["customer"] = {
        "membership": membership,
        "gender": gender,
        "age": age,
        "rating": rating,
        "male_pct": male_pct,
        "core_age_pct": core_age_pct,
        "core_age_groups": ["25-34", "35-44"],
        "star45_pct": star45_pct,
        "star5_pct": star5_pct,
        "has_1star": has_1star,
    }

    # ====== Return ======
    crt = df.groupby("品类")["是否退货"].mean().sort_values(ascending=False) * 100
    by_cat = []
    for cat, rate in crt.items():
        risk = "high" if rate > return_rate + 1 else ("watch" if rate > return_rate else "normal")
        by_cat.append({"name": cat, "rate": round(rate, 1), "risk": risk})

    cheapest = df[df["实际金额"] < 200]
    expensive = df[df["实际金额"] > 5000]
    cheap_ret = round(float(cheapest["是否退货"].mean() * 100), 1) if len(cheapest) > 0 else 0
    exp_ret = round(float(expensive["是否退货"].mean() * 100), 1) if len(expensive) > 0 else 0

    worst_m = max(monthly_items, key=lambda x: x["return_rate"])
    best_m = min(monthly_items, key=lambda x: x["return_rate"])

    stats["return"] = {
        "by_category": by_cat,
        "worst_cat": by_cat[0]["name"],
        "worst_rate": by_cat[0]["rate"],
        "best_cat": by_cat[-1]["name"],
        "best_rate": by_cat[-1]["rate"],
        "rate_gap": round(by_cat[0]["rate"] / by_cat[-1]["rate"], 1),
        "cheap_return_rate": cheap_ret,
        "expensive_return_rate": exp_ret,
        "worst_month": worst_m["month_label"],
        "worst_month_rate": worst_m["return_rate"],
        "best_month": best_m["month_label"],
        "best_month_rate": best_m["return_rate"],
        "revenue_per_1pct_return": round(stats["overview"]["total_rev_wan"] * 0.01, 1),
    }

    # ====== Correlation ======
    num_cols = ["单价", "数量", "原价", "折扣率", "实际金额", "客户评分", "城市等级"]
    available = [c for c in num_cols if c in df.columns]
    if len(available) >= 2:
        corr = df[available].corr().round(3)
        stats["correlation"] = {
            "price_discount": round(float(corr.loc["单价", "折扣率"]) if "单价" in corr.index and "折扣率" in corr.columns else 0, 3),
            "amount_rating": round(float(corr.loc["实际金额", "客户评分"]) if "实际金额" in corr.index and "客户评分" in corr.columns else 0, 3),
            "qty_price": round(float(corr.loc["数量", "单价"]) if "数量" in corr.index and "单价" in corr.columns else 0, 3),
        }
    else:
        stats["correlation"] = {"price_discount": 0, "amount_rating": 0, "qty_price": 0}

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print(f"✅ stats.json saved: {output_path}")
    print(f"   {stats['overview']['n']} rows, {stats['overview']['category_count']} categories, "
          f"{stats['overview']['city_count']} cities, {stats['overview']['months_count']} months")
    return stats


def main():
    if len(sys.argv) < 2:
        print("用法: python compute_stats.py <数据.csv> [输出.json]")
        sys.exit(1)
    dp = sys.argv[1]
    op = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(dp)[0] + "_stats.json"
    compute(dp, op)


if __name__ == "__main__":
    main()
