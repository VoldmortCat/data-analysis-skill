#!/usr/bin/env python3
"""
大屏数据看板生成脚本 (ECharts)
用法: python dashboard_html.py <数据CSV/Excel路径> [输出目录]
"""

import json, os, sys
import pandas as pd
import numpy as np


def load_data(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.csv':
        try:
            return pd.read_csv(path, encoding='utf-8')
        except UnicodeDecodeError:
            return pd.read_csv(path, encoding='gb18030')
    elif ext in ('.xls', '.xlsx'):
        return pd.read_excel(path)
    elif ext == '.json':
        return pd.read_json(path)
    else:
        raise ValueError(f"Unsupported: {ext}")


def find_col(df, keywords):
    for c in df.columns:
        if any(k in c.lower() for k in keywords):
            return c
    return None


def generate_dashboard(data_path, output_dir=None):
    df = load_data(data_path)
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(data_path)) or '.'
    os.makedirs(output_dir, exist_ok=True)

    sales = find_col(df, ['总金额', '销售额', 'amount', 'total', 'sales'])
    city = find_col(df, ['城市', 'city', '地区', 'region'])
    cat = find_col(df, ['类别', '品类', '类型', 'category', 'type'])
    pay = find_col(df, ['支付', 'payment', '付款'])

    date_col = None
    for c in df.columns:
        if df[c].dtype == 'datetime64[ns]':
            date_col = c
            break
    if not date_col:
        for c in df.columns:
            if any(k in c.lower() for k in ['date', 'time', '日期', '时间']):
                try:
                    df[c] = pd.to_datetime(df[c], errors='coerce')
                    if df[c].notna().sum() > 0:
                        date_col = c
                        break
                except Exception:
                    continue

    total_sales = round(float(df[sales].sum())) if sales else 0
    total_orders = len(df)

    ml, mv = [], []
    if date_col and sales:
        dft = df.copy()
        dft['_m'] = dft[date_col].dt.month
        mn = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
              'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        mg = dft.groupby('_m')[sales].sum()
        for m in range(1, 13):
            if m in mg.index:
                ml.append(mn[m - 1])
                mv.append(round(float(mg[m]), 0))

    cn, cv = [], []
    if city and sales:
        cd = df.groupby(city)[sales].sum().sort_values(ascending=False)
        cn = cd.index.tolist()
        cv = [round(float(v), 0) for v in cd.values]

    cgn, cgs = [], []
    if cat:
        cc = df[cat].value_counts()
        cgn = cc.index.tolist()
        if sales:
            cs = df.groupby(cat)[sales].sum()
            cgs = [round(float(v), 0) for v in cs.values]
        else:
            cgs = [int(v) for v in cc.values]

    pn, ps = [], []
    if pay:
        pc = df[pay].value_counts()
        pn = pc.index.tolist()
        if sales:
            pp = df.groupby(pay)[sales].sum()
            ps = [round(float(v), 0) for v in pp.values]
        else:
            ps = [int(v) for v in pc.values]

    data_json = json.dumps({
        'city': {'names': cn, 'values': cv},
        'monthly': {'labels': ml, 'values': mv},
        'category': {'names': cgn, 'sales': cgs},
        'payment': {'names': pn, 'sales': ps},
    }, ensure_ascii=False)

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:100%;height:100%;overflow:hidden;font-family:'Microsoft YaHei','PingFang SC',sans-serif;background:radial-gradient(ellipse at center,#0a0e27,#050816);color:#fff}}
.dashboard{{width:100vw;height:100vh;padding:18px 24px;display:grid;grid-template-rows:80px 90px 1fr 1fr;grid-template-columns:1.2fr 1.2fr 0.8fr;gap:14px}}
.header{{grid-column:1/-1;display:flex;align-items:center;justify-content:space-between;padding:0 20px;position:relative}}
.header::after{{content:'';position:absolute;bottom:0;left:5%;width:90%;height:2px;background:linear-gradient(90deg,transparent,#4facfe,#00f2fe,transparent)}}
.header h1{{font-size:28px;font-weight:700;background:linear-gradient(90deg,#4facfe,#00f2fe);-webkit-background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:4px}}
.kpi-row{{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.kpi-card{{background:linear-gradient(135deg,rgba(20,30,80,0.6),rgba(10,15,40,0.8));border:1px solid rgba(79,172,254,0.15);border-radius:12px;padding:14px 18px;display:flex;flex-direction:column;justify-content:center;position:relative}}
.kpi-card::before{{content:'';position:absolute;top:0;left:0;width:100%;height:3px;background:linear-gradient(90deg,#4facfe,#00f2fe);opacity:.6}}
.kpi-card .label{{font-size:12px;color:rgba(255,255,255,0.5);margin-bottom:4px}}
.kpi-card .value{{font-size:28px;font-weight:700;background:linear-gradient(135deg,#fff,#88ccff);-webkit-background-clip:text;-webkit-text-fill-color:transparent}}
.chart-card{{background:linear-gradient(135deg,rgba(15,20,60,0.5),rgba(8,12,35,0.7));border:1px solid rgba(79,172,254,0.1);border-radius:12px;padding:10px 12px;display:flex;flex-direction:column}}
.chart-card::before{{content:'';position:absolute;top:0;left:0;width:4px;height:100%;background:linear-gradient(180deg,#4facfe,#00f2fe);opacity:.3;border-radius:0 4px 4px 0}}
.chart-card .title{{font-size:13px;font-weight:600;color:rgba(255,255,255,0.7);padding:2px 10px 4px;letter-spacing:1px}}
.chart-container{{flex:1;width:100%;min-height:0}}
.pos1{{grid-column:1;grid-row:3/5}} .pos2{{grid-column:2;grid-row:3/5}} .pos3{{grid-column:3;grid-row:3}} .pos4{{grid-column:3;grid-row:4}}
::-webkit-scrollbar{{width:4px;height:4px}}
::-webkit-scrollbar-track{{background:#0f0f1a}}
::-webkit-scrollbar-thumb{{background:#3a3a6a;border-radius:2px}}
</style>
</head>
<body>
<div class="dashboard">
<div class="header"><div><h1>Data Dashboard</h1></div><div class="time" id="clock">--</div></div>
<div class="kpi-row">
<div class="kpi-card"><div class="label">Total Sales</div><div class="value">{total_sales:,}</div></div>
<div class="kpi-card"><div class="label">Total Orders</div><div class="value">{total_orders:,}</div></div>
<div class="kpi-card"><div class="label">Cities</div><div class="value">{len(cn)}</div></div>
</div>
<div class="chart-card pos1"><div class="title">Sales by City</div><div class="chart-container" id="c1"></div></div>
<div class="chart-card pos2"><div class="title">Monthly Trend</div><div class="chart-container" id="c2"></div></div>
<div class="chart-card pos3"><div class="title">Category</div><div class="chart-container" id="c3"></div></div>
<div class="chart-card pos4"><div class="title">Payment</div><div class="chart-container" id="c4"></div></div>
</div>
<script>
var D={data_json};
function clock(){{var n=new Date();document.getElementById('clock').textContent=n.getHours()+':'+String(n.getMinutes()).padStart(2,'0')+':'+String(n.getSeconds()).padStart(2,'0')}}
clock();setInterval(clock,1000);
var th={{backgroundColor:'transparent',textStyle:{{color:'rgba(255,255,255,0.7)'}},grid:{{top:30,bottom:20,left:45,right:15}}}};
(function(){{var c=echarts.init(document.getElementById('c1'));c.setOption(Object.assign({{}},th,{{xAxis:{{type:'category',data:D.city.names,axisLabel:{{color:'rgba(255,255,255,0.6)'}}}},yAxis:{{type:'value',splitLine:{{lineStyle:{{color:'rgba(79,172,254,0.08)',type:'dashed'}}}}}},series:[{{type:'bar',data:D.city.values,barWidth:'55%',itemStyle:{{borderRadius:[4,4,0,0],color:new echarts.graphic.LinearGradient(0,0,0,1,[{{offset:0,color:'#4facfe'}},{{offset:1,color:'#00f2fe'}}])}}}}]}}));window.addEventListener('resize',function(){{c.resize()}})}})();
(function(){{var c=echarts.init(document.getElementById('c2'));c.setOption(Object.assign({{}},th,{{xAxis:{{type:'category',data:D.monthly.labels,boundaryGap:false,axisLabel:{{color:'rgba(255,255,255,0.6)'}}}},yAxis:{{type:'value',splitLine:{{lineStyle:{{color:'rgba(79,172,254,0.08)',type:'dashed'}}}}}},series:[{{type:'line',smooth:true,data:D.monthly.values,symbol:'circle',lineStyle:{{width:3,color:'#f093fb'}},areaStyle:{{color:new echarts.graphic.LinearGradient(0,0,0,1,[{{offset:0,color:'rgba(240,147,251,0.4)'}},{{offset:1,color:'rgba(240,147,251,0.02)'}}])}}}}]}}));window.addEventListener('resize',function(){{c.resize()}})}})();
(function(){{var c=echarts.init(document.getElementById('c3'));var d=D.category.names.map(function(n,i){{return{{value:D.category.sales[i]||0,name:n}}}});c.setOption({{tooltip:{{trigger:'item',formatter:'{{b}}: {{c}} ({{d}}%)'}},series:[{{type:'pie',radius:['38%','68%'],data:d,color:['#4facfe','#00f2fe','#f093fb','#f5576c']}}]}});window.addEventListener('resize',function(){{c.resize()}})}})();
(function(){{var c=echarts.init(document.getElementById('c4'));var v=D.payment.sales.length>0?D.payment.sales:[1];c.setOption({{radar:{{indicator:D.payment.names.map(function(n){{return{{name:n,max:Math.max.apply(null,v)*1.2||1}}}})}},series:[{{type:'radar',data:[{{value:v,areaStyle:{{color:'rgba(79,172,254,0.2)'}}}}]}}]}});window.addEventListener('resize',function(){{c.resize()}})}})();
</script>
</body>
</html>'''

    path = os.path.join(output_dir, "dashboard.html")
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Dashboard: {path}")
    return path


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python dashboard_html.py <data_path> [output_dir]")
        sys.exit(1)
    r = generate_dashboard(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(f"Dashboard generated: {r}")
