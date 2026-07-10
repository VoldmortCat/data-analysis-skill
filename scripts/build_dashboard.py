#!/usr/bin/env python3
"""自包含赛博朋克大屏生成器 — 数据嵌入 HTML，双击即用

用法: python build_dashboard.py <数据CSV路径> [输出HTML路径]

生成的 HTML 包含：
- 4 个 KPI 指标卡
- 6 个 ECharts 交互图表（城市排行/品类营收/月度趋势/支付方式/双轴对比/评分分布）
- 赛博朋克霓虹主题（暗色背景 + 流光字体 + 渐变色）
- 所有数据嵌入 HTML，无需 fetch CSV，双击即可打开
"""

import argparse, json, os, sys
import pandas as pd
import numpy as np


def load_data(path):
    """加载 CSV/Excel 数据"""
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
        else:
            raise ValueError(f'不支持的文件格式: {ext}')
    except Exception as e:
        raise RuntimeError(f'数据加载失败: {e}')


def df_to_json(df):
    """将 DataFrame 转为可嵌入 HTML 的 JSON 字符串"""
    records = []
    for _, row in df.iterrows():
        r = {}
        for col in df.columns:
            v = row[col]
            if pd.isna(v):
                v = None
            elif isinstance(v, (np.integer,)):
                v = int(v)
            elif isinstance(v, (np.floating,)):
                v = float(v)
            r[col] = v
        records.append(r)
    return json.dumps(records, ensure_ascii=False)


def build_html(data_path, output_path):
    """生成自包含赛博朋克大屏 HTML"""
    print(f'  Load: {data_path}')
    df = load_data(data_path)
    data_json = df_to_json(df)
    n = len(df)
    
    # 智能探测字段名（兼容中文和英文）
    amount_col = '实际金额'
    city_col = '客户城市'
    cat_col = '品类'
    date_col = '下单时间'
    pay_col = '支付方式'
    rating_col = '客户评分'
    
    for c in df.columns:
        cl = c.lower()
        if any(k in cl for k in ['金额', '总额', '实际金额', 'total', 'amount', 'sales', 'revenue']):
            amount_col = c
        if any(k in cl for k in ['城市', 'city', '地区', 'region']):
            city_col = c
        if any(k in cl for k in ['品类', '类别', '类型', 'category', 'type']):
            cat_col = c
        if any(k in cl for k in ['日期', '时间', 'date', 'time', '下单']):
            date_col = c
        if any(k in cl for k in ['支付', 'payment', '付款']):
            pay_col = c
        if any(k in cl for k in ['评分', 'rating', 'score', '星级']):
            rating_col = c
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>CYBER DASHBOARD</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#0a0a1a;font-family:Orbitron,Microsoft YaHei,sans-serif;color:#fff;overflow-x:hidden}}
body::before{{content:"";position:fixed;top:0;left:0;right:0;bottom:0;background:radial-gradient(ellipse at 20% 50%,rgba(0,255,255,0.05) 0%,transparent 50%),radial-gradient(ellipse at 80% 50%,rgba(255,0,255,0.05) 0%,transparent 50%);pointer-events:none;z-index:0}}
.h{{padding:25px;text-align:center;border-bottom:1px solid rgba(0,255,255,0.2);background:linear-gradient(180deg,rgba(0,255,255,0.05) 0%,transparent 100%)}}
.h h1{{font-size:2.2em;font-weight:900;background:linear-gradient(90deg,#00fff7,#ff00ff,#00fff7);background-size:200% auto;-webkit-background-clip:text;-webkit-text-fill-color:transparent;animation:s 3s linear infinite;letter-spacing:4px}}
@keyframes s{{0%{{background-position:0%}}100%{{background-position:200%}}}}
.h .d{{color:rgba(0,255,255,0.6);font-size:.8em;letter-spacing:6px}}
.c{{position:relative;z-index:1;max-width:1600px;margin:0 auto;padding:16px}}
.k{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px}}
.kc{{background:linear-gradient(135deg,rgba(0,255,255,0.08),rgba(255,0,255,0.05));border:1px solid rgba(0,255,255,0.2);border-radius:10px;padding:16px;text-align:center}}
.kc .l{{font-size:.7em;color:rgba(0,255,255,0.7);letter-spacing:2px}}
.kc .v{{font-size:1.8em;font-weight:900;background:linear-gradient(90deg,#00fff7,#00ff88);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-top:4px}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px}}
.b{{background:linear-gradient(135deg,rgba(0,255,255,0.03),rgba(255,0,255,0.02));border:1px solid rgba(0,255,255,0.15);border-radius:10px;padding:12px;min-height:400px}}
.b .t{{font-size:.75em;color:rgba(0,255,255,0.7);letter-spacing:2px;margin-bottom:8px;padding-bottom:6px;border-bottom:1px solid rgba(0,255,255,0.1)}}
.b .ch{{width:100%;height:350px}}
.f{{text-align:center;padding:20px;color:rgba(0,255,255,0.3);font-size:.65em;letter-spacing:3px;border-top:1px solid rgba(0,255,255,0.1)}}
</style></head><body>
<div class="h"><h1>CYBER SALES DASHBOARD</h1><div class="d">{n} RECORDS</div></div>
<div class="c"><div class="k" id="kp"></div>
<div class="g"><div class="b"><div class="t">TOP 10 CITIES</div><div class="ch" id="c1"></div></div><div class="b"><div class="t">CATEGORY REVENUE</div><div class="ch" id="c2"></div></div></div>
<div class="g"><div class="b"><div class="t">MONTHLY TREND</div><div class="ch" id="c3"></div></div><div class="b"><div class="t">PAYMENT METHOD</div><div class="ch" id="c4"></div></div></div>
<div class="g"><div class="b"><div class="t">ORDERS vs REVENUE</div><div class="ch" id="c5"></div></div><div class="b"><div class="t">RATING</div><div class="ch" id="c6"></div></div></div>
</div><div class="f">CYBER ANALYSIS v2.0 | HERMES AGENT</div>
<script>
var DATA = {data_json};
var C="#00fff7",M="#ff00ff",TC="rgba(0,255,255,0.6)";
var TL={{type:"axis",backgroundColor:"rgba(10,10,30,0.9)",borderColor:"rgba(0,255,255,0.3)",textStyle:{{color:"#fff"}}}};
var n=DATA.length,rev=0,ret=0;
for(var i=0;i<n;i++){{rev+=DATA[i].{amount_col}||0;if(DATA[i].是否退货)ret++;}}
document.getElementById("kp").innerHTML=
'<div class=kc><div class=l>TOTAL ORDERS</div><div class=v>'+n+'</div></div>'+
'<div class=kc><div class=l>TOTAL REVENUE</div><div class=v>\\u00a5'+(rev/10000).toFixed(1)+'\\u4e07</div></div>'+
'<div class=kc><div class=l>AVG ORDER</div><div class=v>\\u00a5'+(rev/n).toFixed(0)+'</div></div>'+
'<div class=kc><div class=l>RETURN RATE</div><div class=v>'+(ret/n*100).toFixed(1)+'%</div></div>';
function ch(id,o){{var e=echarts.init(document.getElementById(id));e.setOption(o);window.addEventListener("resize",function(){{e.resize();}});}}
var cm={{}};for(var i=0;i<n;i++){{cm[DATA[i].{city_col}]=(cm[DATA[i].{city_col}]||0)+1;}}
var cs=Object.entries(cm).sort(function(a,b){{return b[1]-a[1]}}).slice(0,10);
ch("c1",{{backgroundColor:"transparent",tooltip:TL,grid:{{top:15,right:10,bottom:15,left:70}},xAxis:{{type:"value",axisLabel:{{color:TC}}}},yAxis:{{type:"category",data:cs.map(function(x){{return x[0]}}),axisLabel:{{color:TC,fontSize:10}}}},series:[{{type:"bar",data:cs.map(function(x){{return x[1]}}),itemStyle:{{color:{{type:"linear",x:0,y:0,x2:1,y2:0,colorStops:[{{offset:0,color:C}},{{offset:1,color:M}}]}}}},barWidth:14,label:{{show:true,position:"right",color:C,fontSize:10}},animationDuration:1500}}]}});
var cr={{}};for(var i=0;i<n;i++){{var c=DATA[i].{cat_col};cr[c]=(cr[c]||0)+(DATA[i].{amount_col}||0);}}
var crs=Object.entries(cr).sort(function(a,b){{return b[1]-a[1]}});
ch("c2",{{backgroundColor:"transparent",tooltip:{{...TL,formatter:"{{b}}: \\u00a5{{c}}\\u4e07"}},series:[{{type:"pie",radius:["35%","65%"],data:crs.map(function(c){{return{{name:c[0],value:(c[1]/10000).toFixed(1)}}}}),label:{{color:TC,formatter:"{{b}}\\n{{d}}%"}},labelLine:{{lineStyle:{{color:"rgba(0,255,255,0.2)"}}}},itemStyle:{{color:[C,M,"#00ff88","#ffcc00","#ff6600","#ff3366"],borderColor:"rgba(10,10,30,0.8)",borderWidth:2}},emphasis:{{itemStyle:{{shadowBlur:20,shadowColor:"rgba(0,255,255,0.4)"}}}},animationDuration:1500}}]}});
var mm={{}};for(var i=0;i<n;i++){{var d=DATA[i].{date_col};if(!d)continue;var m=d.substring(0,7);mm[m]=(mm[m]||0)+(DATA[i].{amount_col}||0);}}
var ms=Object.entries(mm).sort();
ch("c3",{{backgroundColor:"transparent",tooltip:TL,grid:{{top:15,right:15,bottom:25,left:55}},xAxis:{{type:"category",data:ms.map(function(m){{return m[0].substring(5)+"\\u6708"}}),axisLabel:{{color:TC}}}},yAxis:{{type:"value",axisLabel:{{color:TC,formatter:"{{value}}\\u4e07"}},splitLine:{{lineStyle:{{color:"rgba(0,255,255,0.05)",type:"dashed"}}}}}},series:[{{type:"line",data:ms.map(function(m){{return Math.round(m[1]/10000*100)/100}}),smooth:true,symbol:"circle",symbolSize:6,lineStyle:{{color:C,width:3,shadowBlur:10,shadowColor:"rgba(0,255,255,0.3)"}},areaStyle:{{color:{{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{{offset:0,color:"rgba(0,255,255,0.3)"}},{{offset:0.7,color:"rgba(0,255,255,0.02)"}}]}}}},itemStyle:{{color:C}},animationDuration:2000}}]}});
var pm={{}};for(var i=0;i<n;i++){{pm[DATA[i].{pay_col}]=(pm[DATA[i].{pay_col}]||0)+1;}}
ch("c4",{{backgroundColor:"transparent",tooltip:{{...TL,formatter:"{{b}}: {{c}} ({{d}}%)"}},series:[{{type:"pie",radius:["35%","65%"],data:Object.entries(pm).map(function(p){{return{{name:p[0],value:p[1]}}}}),label:{{color:TC,formatter:"{{b}}\\n{{d}}%"}},labelLine:{{lineStyle:{{color:"rgba(0,255,255,0.2)"}}}},itemStyle:{{color:[C,M,"#ffcc00","#00ff88","#9966ff"],borderColor:"rgba(10,10,30,0.8)",borderWidth:2}},animationDuration:1500}}]}});
var co={{}};for(var i=0;i<n;i++){{var c=DATA[i].{cat_col};if(!co[c])co[c]={{o:0,r:0}};co[c].o+=1;co[c].r+=DATA[i].{amount_col}||0;}}
var cos=Object.entries(co).sort(function(a,b){{return b[1].o-a[1].o}});
ch("c5",{{backgroundColor:"transparent",tooltip:TL,grid:{{top:15,right:55,bottom:25,left:45}},xAxis:{{type:"category",data:cos.map(function(c){{return c[0]}}),axisLabel:{{color:TC,rotate:15}}}},yAxis:[{{type:"value",axisLabel:{{color:C}}}},{{type:"value",axisLabel:{{color:M,formatter:"{{value}}\\u4e07"}}}}],series:[{{type:"bar",data:cos.map(function(c){{return c[1].o}}),itemStyle:{{color:{{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{{offset:0,color:"rgba(0,255,255,0.8)"}},{{offset:1,color:"rgba(0,255,255,0.1)"}}]}}}},barWidth:"35%"}},{{type:"line",data:cos.map(function(c){{return Math.round(c[1].r/10000*10)/10}}),yAxisIndex:1,smooth:true,symbol:"diamond",symbolSize:8,lineStyle:{{color:M,width:3}},itemStyle:{{color:M}}}}]}});
var rm={{}};for(var i=0;i<n;i++){{var r=Math.round(DATA[i].{rating_col}||0);if(r>=1&&r<=5)rm[r]=(rm[r]||0)+1;}}
ch("c6",{{backgroundColor:"transparent",tooltip:TL,grid:{{top:15,right:10,bottom:25,left:45}},xAxis:{{type:"category",data:["1\\u2605","2\\u2605","3\\u2605","4\\u2605","5\\u2605"],axisLabel:{{color:TC}}}},yAxis:{{type:"value",axisLabel:{{color:TC}},splitLine:{{lineStyle:{{color:"rgba(0,255,255,0.05)"}}}}}},series:[{{type:"bar",data:[1,2,3,4,5].map(function(r){{return rm[r]||0}}),itemStyle:{{color:["#ff3366","#ff6600","#ffcc00","#00ff88","#00ff88"]}},barWidth:"55%",label:{{show:true,position:"top",color:TC,fontSize:11}},animationDuration:1500}}]}});
</script></body></html>'''
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    size_kb = os.path.getsize(output_path) // 1024
    print(f'  Output: {output_path} ({size_kb} KB, {n} records)')
    print(f'  Double-click {os.path.basename(output_path)} to open in browser')


def main():
    ap = argparse.ArgumentParser(description='自包含赛博朋克大屏生成器')
    ap.add_argument('data_path', help='数据文件路径（CSV/Excel/JSON）')
    ap.add_argument('output', nargs='?', help='输出 HTML 路径（默认同目录）')
    args = ap.parse_args()
    if not os.path.exists(args.data_path):
        print(f'File not found: {args.data_path}')
        sys.exit(1)
    out = args.output or os.path.splitext(args.data_path)[0] + '_dashboard.html'
    build_html(args.data_path, out)


if __name__ == '__main__':
    main()
