#!/usr/bin/env python3
"""
多模块分页赛博朋克大屏生成器 — 数据嵌入 HTML，双击即用

用法: python build_multipage_dashboard.py <数据.csv> <输出.html>

生成包含 6 个标签页的交互式看板:
  1. 📊 总览 — KPI 卡片 + 月度柱状图 + 每日订单走势
  2. 🏙️ 城市分析 — Top10 排行 + 气泡图 + 散点矩阵
  3. 📦 品类分析 — 双轴对比 + 环形图 + 箱线图
  4. 📈 趋势分析 — 月度双轴趋势 + 支付占比 + 支付趋势堆叠图
  5. 👥 客户画像 — 评分1-5星 + 会员等级 + 性别 + 年龄×品类
  6. ⚠️ 退货风险 — 品类退货率 + 月度退货趋势 + 相关性热力图

模板固定，每次只需换 CSV 数据源即可。
"""

import argparse, json, os, sys
import pandas as pd
import numpy as np
from datetime import datetime

# ============================================================
# HTML 模板 — 固定不变
# ============================================================

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>销售数据 · 赛博大屏</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"Microsoft YaHei","PingFang SC",sans-serif;background:#0a0e17;color:#e0e6ed;overflow-x:hidden;min-height:100vh}
.hdr{position:relative;z-index:1;background:linear-gradient(135deg,#0f1729 0%,#1a2744 50%,#0f1729 100%);border-bottom:1px solid rgba(255,255,255,0.06);padding:18px 40px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}
.hdr-l h1{font-size:1.6em;font-weight:800;background:linear-gradient(90deg,#ff6b6b,#feca57,#48dbfb,#ff9ff3);-webkit-background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:3px}
.hdr-l span{font-size:0.75em;color:rgba(255,255,255,0.4);letter-spacing:5px;margin-left:12px}
.hdr-r{display:flex;gap:24px;flex-wrap:wrap;font-size:0.85em}
.hdr-r .s .v{font-weight:700;color:#feca57}.hdr-r .s .l{font-size:0.7em;color:rgba(255,255,255,0.35);letter-spacing:1px}
.tabs{position:relative;z-index:1;display:flex;background:rgba(15,20,35,0.95);border-bottom:1px solid rgba(255,255,255,0.05);padding:0 40px;overflow-x:auto}
.tab{padding:14px 22px;font-size:0.85em;color:rgba(255,255,255,0.45);cursor:pointer;border-bottom:2px solid transparent;transition:all 0.3s;white-space:nowrap;letter-spacing:1px}
.tab:hover{color:rgba(255,255,255,0.8)}
.tab.active{color:#fff;border-bottom-color:#ff6b6b;background:rgba(255,107,107,0.06)}
.tab .ic{margin-right:6px}
.ct{position:relative;z-index:1;max-width:1500px;margin:0 auto;padding:20px 30px}
.page{display:none;animation:fadeIn 0.4s ease}
.page.active{display:block}
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.kpi-row{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px}
.kpi{background:linear-gradient(135deg,rgba(255,255,255,0.03),rgba(255,255,255,0.01));border:1px solid rgba(255,255,255,0.06);border-radius:12px;padding:20px 24px;position:relative;overflow:hidden}
.kpi::before{content:"";position:absolute;top:0;left:0;width:4px;height:100%}
.kpi.k1::before{background:#ff6b6b}.kpi.k2::before{background:#feca57}.kpi.k3::before{background:#48dbfb}.kpi.k4::before{background:#ff9ff3}
.kpi .kv{font-size:2em;font-weight:800;margin-top:4px}
.kpi.k1 .kv{color:#ff6b6b}.kpi.k2 .kv{color:#feca57}.kpi.k3 .kv{color:#48dbfb}.kpi.k4 .kv{color:#ff9ff3}
.kpi .kl{font-size:0.75em;color:rgba(255,255,255,0.45);letter-spacing:2px}
.chart-row{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}
.chart-row.single{grid-template-columns:1fr}
.panel{background:rgba(20,30,50,0.7);border:1px solid rgba(255,255,255,0.05);border-radius:12px;padding:16px}
.panel .pt{font-size:0.8em;color:rgba(255,255,255,0.5);letter-spacing:1px;margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid rgba(255,255,255,0.04)}
.panel .pc{width:100%;height:380px}
.panel.full{grid-column:1/-1}
.ft{text-align:center;padding:20px;color:rgba(255,255,255,0.12);font-size:0.7em;letter-spacing:4px;border-top:1px solid rgba(255,255,255,0.03)}
@media(max-width:1000px){.chart-row,.kpi-row{grid-template-columns:1fr}.hdr{padding:16px 20px}.tabs{padding:0 12px}}
</style></head><body>
<div class="hdr"><div class="hdr-l"><h1>◆ 销售数据赛博大屏</h1><span>CYBER ANALYTICS v3.0</span></div>
<div class="hdr-r"><div class="s"><div class="v">__N__</div><div class="l">订单总量</div></div>
<div class="s"><div class="v">¥__TOTAL_REV__万</div><div class="l">总营收</div></div>
<div class="s"><div class="v">¥__AVG_ORDER__</div><div class="l">客单价</div></div>
<div class="s"><div class="v">__RETURN_RATE__%</div><div class="l">退货率</div></div></div></div>
<div class="tabs">
<div class="tab active" onclick="switchPage(this,'overview')"><span class="ic">📊</span>总览</div>
<div class="tab" onclick="switchPage(this,'city')"><span class="ic">🏙️</span>城市分析</div>
<div class="tab" onclick="switchPage(this,'category')"><span class="ic">📦</span>品类分析</div>
<div class="tab" onclick="switchPage(this,'trend')"><span class="ic">📈</span>趋势分析</div>
<div class="tab" onclick="switchPage(this,'customer')"><span class="ic">👥</span>客户画像</div>
<div class="tab" onclick="switchPage(this,'risk')"><span class="ic">⚠️</span>退货风险</div>
</div>
<div class="ct">

<div class="page active" id="page-overview">
<div class="kpi-row">
<div class="kpi k1"><div class="kl">📦 总订单量</div><div class="kv">__N__</div></div>
<div class="kpi k2"><div class="kl">💰 总营收</div><div class="kv">¥__TOTAL_REV__万</div></div>
<div class="kpi k3"><div class="kl">🧾 客单价</div><div class="kv">¥__AVG_ORDER__</div></div>
<div class="kpi k4"><div class="kl">🔄 退货率</div><div class="kv">__RETURN_RATE__%</div></div>
</div>
<div class="chart-row"><div class="panel full"><div class="pt">📋 数据摘要</div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;padding-top:12px;color:rgba(255,255,255,0.7);font-size:0.9em">
<div style="text-align:center;padding:16px;background:rgba(255,107,107,0.06);border-radius:8px"><div style="font-size:1.6em;color:#ff6b6b;font-weight:700">__CITY_COUNT__</div><div style="margin-top:4px">覆盖城市</div></div>
<div style="text-align:center;padding:16px;background:rgba(254,202,87,0.06);border-radius:8px"><div style="font-size:1.6em;color:#feca57;font-weight:700">__PROV_COUNT__</div><div style="margin-top:4px">覆盖省份</div></div>
<div style="text-align:center;padding:16px;background:rgba(72,219,251,0.06);border-radius:8px"><div style="font-size:1.6em;color:#48dbfb;font-weight:700">__CAT_COUNT__</div><div style="margin-top:4px">产品品类</div></div>
<div style="text-align:center;padding:16px;background:rgba(255,159,243,0.06);border-radius:8px"><div style="font-size:1.6em;color:#ff9ff3;font-weight:700">__PROD_COUNT__</div><div style="margin-top:4px">产品数</div></div>
</div></div></div>
<div class="chart-row">
<div class="panel"><div class="pt">🗓 月度销售额分布</div><div class="pc" id="c-time-range"></div></div>
<div class="panel"><div class="pt">📊 每日订单量走势</div><div class="pc" id="c-daily"></div></div>
</div></div>

<div class="page" id="page-city">
<div class="chart-row">
<div class="panel"><div class="pt"><span style="color:#ff6b6b">●</span> Top 10 城市订单量</div><div class="pc" id="c-city-bar"></div></div>
<div class="panel"><div class="pt"><span style="color:#48dbfb">●</span> 城市销售额气泡图</div><div class="pc" id="c-city-bubble"></div></div>
</div>
<div class="chart-row single"><div class="panel full"><div class="pt"><span style="color:#feca57">●</span> 城市订单量 × 销售额矩阵</div><div class="pc" id="c-city-scatter" style="height:400px"></div></div></div>
</div>

<div class="page" id="page-category">
<div class="chart-row">
<div class="panel"><div class="pt"><span style="color:#ff9ff3">●</span> 品类 订单量 vs 销售额</div><div class="pc" id="c-cat-dual"></div></div>
<div class="panel"><div class="pt"><span style="color:#48dbfb">●</span> 品类营收占比</div><div class="pc" id="c-cat-pie"></div></div>
</div>
<div class="chart-row single"><div class="panel full"><div class="pt"><span style="color:#feca57">●</span> 各品类金额分布箱线图</div><div class="pc" id="c-cat-box" style="height:400px"></div></div></div>
</div>

<div class="page" id="page-trend">
<div class="chart-row single"><div class="panel full"><div class="pt"><span style="color:#ff6b6b">●</span> 月度销售额 & 订单量趋势</div><div class="pc" id="c-monthly" style="height:400px"></div></div></div>
<div class="chart-row">
<div class="panel"><div class="pt"><span style="color:#48dbfb">●</span> 支付方式占比</div><div class="pc" id="c-payment"></div></div>
<div class="panel"><div class="pt"><span style="color:#ff9ff3">●</span> 各支付方式月度趋势</div><div class="pc" id="c-pay-trend"></div></div>
</div></div>

<div class="page" id="page-customer">
<div class="chart-row">
<div class="panel"><div class="pt"><span style="color:#feca57">●</span> 客户评分分布（1-5星）</div><div class="pc" id="c-rating"></div></div>
<div class="panel"><div class="pt"><span style="color:#ff6b6b">●</span> 会员等级 × 客单价</div><div class="pc" id="c-member"></div></div>
</div>
<div class="chart-row">
<div class="panel"><div class="pt"><span style="color:#48dbfb">●</span> 性别 & 年龄组分布</div><div class="pc" id="c-gender-age"></div></div>
<div class="panel"><div class="pt"><span style="color:#ff9ff3">●</span> 各年龄段品类偏好</div><div class="pc" id="c-age-cat"></div></div>
</div></div>

<div class="page" id="page-risk">
<div class="chart-row">
<div class="panel"><div class="pt"><span style="color:#ff6b6b">●</span> 各品类退货率</div><div class="pc" id="c-ret-cat"></div></div>
<div class="panel"><div class="pt"><span style="color:#ff9ff3">●</span> 月度退货率趋势</div><div class="pc" id="c-ret-monthly"></div></div>
</div>
<div class="chart-row single"><div class="panel full"><div class="pt"><span style="color:#48dbfb">●</span> 数值变量相关性热力图</div><div class="pc" id="c-corr" style="height:450px"></div></div></div>
</div>

</div><div class="ft">◆ CYBER ANALYTICS DASHBOARD v3.0 ◆ HERMES AGENT ◆</div>

<script>
var DATA = __DATA_JSON__;
var N = __N__;
var n = N;

var C1="#ff6b6b",C2="#feca57",C3="#48dbfb",C4="#ff9ff3",C5="#54a0ff",C6="#5f27cd",C7="#01a3a4",C8="#f368e0",C9="#ff9f43",C10="#00d2d3";
var PAL=[C1,C2,C3,C4,C5,C6,C7,C8,C9,C10,"#ee5a24","#0abde3","#10ac84","#ff6348"];

function switchPage(el,pg){
  document.querySelectorAll(".tab").forEach(function(t){t.classList.remove("active")});
  el.classList.add("active");
  document.querySelectorAll(".page").forEach(function(p){p.classList.remove("active")});
  document.getElementById("page-"+pg).classList.add("active");
  setTimeout(function(){initPage(pg)},100);
}

function ch(id,opt){
  var dom=document.getElementById(id);if(!dom)return;
  if(dom._e)dom._e.dispose();
  var e=echarts.init(dom);e.setOption(opt);dom._e=e;
  window.addEventListener("resize",function(){try{e.resize()}catch(ex){}});
}

var TL={trigger:"axis",backgroundColor:"rgba(15,25,45,0.95)",borderColor:"rgba(255,255,255,0.1)",textStyle:{color:"#ddd",fontSize:12}};
var TL2={trigger:"item",backgroundColor:"rgba(15,25,45,0.95)",borderColor:"rgba(255,255,255,0.1)",textStyle:{color:"#ddd",fontSize:12}};

var co={};var cr={};var mo={};var mr={};var mret={};
var pay={};var rat={};var memb={};var mavg={};var gen={};var ag={};
var catO={};var catR={};var catRet={};var catTot={};
DATA.forEach(function(d){
  co[d.客户城市]=(co[d.客户城市]||0)+1;cr[d.客户城市]=(cr[d.客户城市]||0)+(d.实际金额||0);
  catO[d.品类]=(catO[d.品类]||0)+1;catR[d.品类]=(catR[d.品类]||0)+(d.实际金额||0);
  catTot[d.品类]=(catTot[d.品类]||0)+1;if(d.是否退货)catRet[d.品类]=(catRet[d.品类]||0)+1;
  var m=d.下单时间?d.下单时间.substring(0,7):null;if(m){mo[m]=(mo[m]||0)+1;mr[m]=(mr[m]||0)+(d.实际金额||0);mret[m]=mret[m]||{t:0,r:0};mret[m].t++;if(d.是否退货)mret[m].r++;}
  pay[d.支付方式]=(pay[d.支付方式]||0)+1;
  var rt=Math.round(d.客户评分||3);rat[rt]=(rat[rt]||0)+1;
  memb[d.会员等级]=(memb[d.会员等级]||0)+1;mavg[d.会员等级]=mavg[d.会员等级]||{t:0,r:0};mavg[d.会员等级].t++;mavg[d.会员等级].r+=(d.实际金额||0);
  gen[d.性别]=(gen[d.性别]||0)+1;ag[d.年龄组]=(ag[d.年龄组]||0)+1;
});
var cities=Object.keys(co).sort(function(a,b){return co[b]-co[a]});
var cats=Object.keys(catO).sort(function(a,b){return catR[b]-catR[a]});
var mons=Object.keys(mo).sort();
var pns=Object.keys(pay);
var mkeys=Object.keys(memb);

function initPage(pg){
  if(pg=="overview")initOv();else if(pg=="city")initCi();else if(pg=="category")initCa();
  else if(pg=="trend")initTr();else if(pg=="customer")initCu();else if(pg=="risk")initRi();
}

function initOv(){
  ch("c-time-range",{
    tooltip:TL,grid:{top:15,right:15,bottom:30,left:50},
    xAxis:{type:"category",data:mons.map(function(m){return m.substring(5)+"月"}),axisLabel:{color:"rgba(255,255,255,0.4)",fontSize:10}},
    yAxis:{type:"value",axisLabel:{color:"rgba(255,255,255,0.4)",formatter:"{value}万"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    series:[{type:"bar",data:mons.map(function(m){return Math.round(mr[m]/100)}),itemStyle:{color:{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:C1},{offset:1,color:"rgba(255,107,107,0.2)"}]}},barWidth:"50%"}]
  });
  var daily={};
  DATA.forEach(function(d){var day=d.下单时间?d.下单时间.substring(0,10):null;if(day)daily[day]=(daily[day]||0)+1;});
  var days=Object.keys(daily).sort();
  ch("c-daily",{
    tooltip:TL,grid:{top:15,right:15,bottom:30,left:45},
    xAxis:{type:"category",data:days,axisLabel:{color:"rgba(255,255,255,0.4)",fontSize:9,interval:Math.floor(days.length/8)}},
    yAxis:{type:"value",axisLabel:{color:"rgba(255,255,255,0.4)"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    series:[{type:"line",data:days.map(function(d){return daily[d]}),smooth:true,symbol:"none",lineStyle:{color:C3,width:2,shadowBlur:10,shadowColor:"rgba(72,219,251,0.3)"},areaStyle:{color:{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:"rgba(72,219,251,0.25)"},{offset:1,color:"rgba(72,219,251,0.01)"}]}}}]
  });
}

function initCi(){
  var t10=cities.slice(0,10).reverse();
  ch("c-city-bar",{
    tooltip:TL,grid:{top:15,right:20,bottom:15,left:70},
    xAxis:{type:"value",axisLabel:{color:"rgba(255,255,255,0.4)"}},
    yAxis:{type:"category",data:t10,axisLabel:{color:"#e0e6ed",fontSize:11}},
    series:[{type:"bar",data:t10.map(function(c){return co[c]}),itemStyle:{color:{type:"linear",x:0,y:0,x2:1,y2:0,colorStops:[{offset:0,color:C1},{offset:1,color:C5}]}},barWidth:16,label:{show:true,position:"right",color:"rgba(255,255,255,0.6)",fontSize:10}}]
  });
  var bub=cities.slice(0,15).map(function(c){return{name:c,value:[Math.log(co[c]+1)*8,Math.log(cr[c]/10000+1)*15,co[c],Math.round(cr[c]/10000*10)/10]}});
  ch("c-city-bubble",{
    tooltip:{trigger:"item",formatter:function(p){return p.name+"<br/>订单: "+p.data.value[2]+"<br/>销售额: ¥"+p.data.value[3]+"万"}},
    grid:{top:15,right:15,bottom:30,left:55},
    xAxis:{type:"value",name:"订单量(log)",nameTextStyle:{color:"rgba(255,255,255,0.3)"},axisLabel:{color:"rgba(255,255,255,0.3)"},splitLine:{show:false}},
    yAxis:{type:"value",name:"销售额(log)",nameTextStyle:{color:"rgba(255,255,255,0.3)"},axisLabel:{color:"rgba(255,255,255,0.3)"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    series:[{type:"scatter",data:bub,symbolSize:function(d){return d[2]*0.4+8},itemStyle:{color:function(p){return PAL[p.dataIndex%PAL.length]}},label:{show:true,formatter:function(p){return p.name},position:"top",color:"rgba(255,255,255,0.5)",fontSize:9}}]
  });
  var sd=cities.slice(0,20).map(function(c){return[co[c],Math.round(cr[c]/10000*10)/10,c]});
  ch("c-city-scatter",{
    tooltip:TL,grid:{top:15,right:15,bottom:30,left:60},
    xAxis:{type:"value",name:"订单量",nameTextStyle:{color:"rgba(255,255,255,0.3)"},axisLabel:{color:"rgba(255,255,255,0.3)"},splitLine:{show:false}},
    yAxis:{type:"value",name:"销售额(万)",nameTextStyle:{color:"rgba(255,255,255,0.3)"},axisLabel:{color:"rgba(255,255,255,0.3)"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    series:[{type:"scatter",data:sd,symbolSize:12,itemStyle:{color:function(p){return PAL[p.dataIndex%PAL.length]}},label:{show:true,formatter:function(p){return p.data[2]},position:"right",color:"rgba(255,255,255,0.5)",fontSize:10},emphasis:{scale:1.5}}]
  });
}

function initCa(){
  ch("c-cat-dual",{
    tooltip:TL,grid:{top:15,right:50,bottom:30,left:45},
    xAxis:{type:"category",data:cats,axisLabel:{color:"#e0e6ed",rotate:20,fontSize:10}},
    yAxis:[{type:"value",name:"订单量",nameTextStyle:{color:C4},axisLabel:{color:C4}},{type:"value",name:"销售额(万)",nameTextStyle:{color:C3},axisLabel:{color:C3,formatter:"{value}万"}}],
    series:[{type:"bar",data:cats.map(function(c){return catO[c]}),itemStyle:{color:{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:C4},{offset:1,color:"rgba(255,159,243,0.15)"}]}},barWidth:"50%"},{type:"line",yAxisIndex:1,data:cats.map(function(c){return Math.round(catR[c]/10000*10)/10}),smooth:true,symbol:"circle",symbolSize:8,lineStyle:{color:C3,width:3},itemStyle:{color:C3,borderColor:"#fff",borderWidth:2}}]
  });
  ch("c-cat-pie",{
    tooltip:TL2,
    series:[{type:"pie",radius:["40%","70%"],data:cats.map(function(c,i){return{name:c,value:Math.round(catR[c]/10000*10)/10}}),label:{color:"rgba(255,255,255,0.6)",formatter:"{b}\n{d}%"},labelLine:{lineStyle:{color:"rgba(255,255,255,0.15)"}},itemStyle:{color:function(p){return PAL[p.dataIndex%PAL.length]},borderColor:"rgba(10,15,25,0.8)",borderWidth:2},emphasis:{itemStyle:{shadowBlur:20,shadowColor:"rgba(255,255,255,0.2)"}}}]
  });
  var cpr=cats.map(function(c){var pr=DATA.filter(function(d){return d.品类==c}).map(function(d){return d.实际金额});pr.sort(function(a,b){return a-b});if(pr.length==0)return[0,0,0,0,0];var q1=pr[Math.floor(pr.length*0.25)],med=pr[Math.floor(pr.length*0.5)],q3=pr[Math.floor(pr.length*0.75)];return[pr[0],q1,med,q3,pr[pr.length-1]]});
  ch("c-cat-box",{
    tooltip:TL,grid:{top:15,right:15,bottom:50,left:60},
    xAxis:{type:"category",data:cats,axisLabel:{color:"#e0e6ed",rotate:30,fontSize:10}},
    yAxis:{type:"value",name:"金额(元)",nameTextStyle:{color:"rgba(255,255,255,0.4)"},axisLabel:{color:"rgba(255,255,255,0.4)",formatter:"¥{value}"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    series:[{type:"boxplot",data:cpr,itemStyle:{color:{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:C2},{offset:1,color:C10}]},borderColor:"rgba(255,255,255,0.4)"},boxWidth:["40%","60%"]}]
  });
}

function initTr(){
  ch("c-monthly",{
    tooltip:TL,grid:{top:15,right:50,bottom:30,left:50},
    xAxis:{type:"category",data:mons.map(function(m){return m.substring(5)+"月"}),axisLabel:{color:"#e0e6ed"}},
    yAxis:[{type:"value",name:"订单量",nameTextStyle:{color:C1},axisLabel:{color:C1},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},{type:"value",name:"销售额(万)",nameTextStyle:{color:C3},axisLabel:{color:C3,formatter:"{value}万"}}],
    series:[{type:"bar",data:mons.map(function(m){return mo[m]}),itemStyle:{color:{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:"rgba(255,107,107,0.8)"},{offset:1,color:"rgba(255,107,107,0.1)"}]}},barWidth:"35%",barGap:"20%"},{type:"line",yAxisIndex:1,data:mons.map(function(m){return Math.round(mr[m]/10000*10)/10}),smooth:true,symbol:"circle",symbolSize:7,lineStyle:{color:C3,width:3,shadowBlur:10,shadowColor:"rgba(72,219,251,0.4)"},areaStyle:{color:{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:"rgba(72,219,251,0.25)"},{offset:1,color:"rgba(72,219,251,0.01)"}]}},itemStyle:{color:C3}}]
  });
  ch("c-payment",{
    tooltip:TL2,
    series:[{type:"pie",radius:["40%","70%"],data:pns.map(function(p,i){return{name:p,value:pay[p]}}),label:{color:"rgba(255,255,255,0.6)",formatter:"{b}\n{d}%"},labelLine:{lineStyle:{color:"rgba(255,255,255,0.15)"}},itemStyle:{color:function(p){return PAL[p.dataIndex%PAL.length]},borderColor:"rgba(10,15,25,0.8)",borderWidth:2}}]
  });
  var pd={};
  DATA.forEach(function(d){var m=d.下单时间?d.下单时间.substring(0,7):null;if(!m)return;pd[m]=pd[m]||{};pd[m][d.支付方式]=(pd[m][d.支付方式]||0)+1;});
  var ms2=Object.keys(pd).sort();
  var s2=pns.map(function(p,i){return{name:p,type:"line",stack:"total",data:ms2.map(function(m){return pd[m][p]||0}),smooth:true,areaStyle:{opacity:0.5},lineStyle:{width:1},itemStyle:{color:PAL[i%PAL.length]},symbol:"none"}});
  ch("c-pay-trend",{
    tooltip:{trigger:"axis"},grid:{top:15,right:15,bottom:30,left:45},
    xAxis:{type:"category",data:ms2.map(function(m){return m.substring(5)+"月"}),axisLabel:{color:"rgba(255,255,255,0.4)",fontSize:10}},
    yAxis:{type:"value",axisLabel:{color:"rgba(255,255,255,0.4)"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    series:s2
  });
}

function initCu(){
  ch("c-rating",{
    tooltip:TL,grid:{top:15,right:15,bottom:25,left:45},
    xAxis:{type:"category",data:["1星","2星","3星","4星","5星"],axisLabel:{color:"#e0e6ed"}},
    yAxis:{type:"value",axisLabel:{color:"rgba(255,255,255,0.4)"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    series:[{type:"bar",data:[rat[1]||0,rat[2]||0,rat[3]||0,rat[4]||0,rat[5]||0],
      itemStyle:{color:function(p){return ["#ff4757","#ff6b6b","#feca57","#7bed9f","#2ed573"][p.dataIndex]}},
      barWidth:"55%",label:{show:true,position:"top",color:"rgba(255,255,255,0.6)",fontSize:12,fontWeight:"bold"}}]
  });
  ch("c-member",{
    tooltip:TL,grid:{top:15,right:45,bottom:25,left:55},
    xAxis:{type:"category",data:mkeys,axisLabel:{color:"#e0e6ed",fontSize:10}},
    yAxis:[{type:"value",name:"订单量",nameTextStyle:{color:C1},axisLabel:{color:C1},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},{type:"value",name:"客单价",nameTextStyle:{color:C3},axisLabel:{color:C3,formatter:"¥{value}"}}],
    series:[{type:"bar",data:mkeys.map(function(k){return memb[k]}),itemStyle:{color:{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:C1},{offset:1,color:"rgba(255,107,107,0.15)"}]}},barWidth:"40%"},{type:"line",yAxisIndex:1,data:mkeys.map(function(k){return Math.round(mavg[k].r/mavg[k].t)}),smooth:true,symbol:"diamond",symbolSize:10,lineStyle:{color:C3,width:3},itemStyle:{color:C3,borderColor:"#fff",borderWidth:2}}]
  });
  ch("c-gender-age",{
    tooltip:TL,grid:{top:15,right:15,bottom:25,left:45},
    xAxis:{type:"category",data:Object.keys(gen),axisLabel:{color:"#e0e6ed"}},
    yAxis:{type:"value",axisLabel:{color:"rgba(255,255,255,0.4)"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    series:[{type:"bar",data:Object.values(gen),barWidth:"45%",itemStyle:{color:function(p){return p.dataIndex==0?C5:C4}},label:{show:true,position:"top",color:"rgba(255,255,255,0.6)",fontSize:11,fontWeight:"bold"}}]
  });
  var akeys=Object.keys(ag).sort();
  var acm={};
  DATA.forEach(function(d){acm[d.年龄组]=acm[d.年龄组]||{};acm[d.年龄组][d.品类]=(acm[d.年龄组][d.品类]||0)+1;});
  var s3=cats.map(function(c,i){return{name:c,type:"bar",stack:"total",data:akeys.map(function(a){return acm[a]?acm[a][c]||0:0}),itemStyle:{color:PAL[i%PAL.length]},barWidth:"50%"}});
  ch("c-age-cat",{
    tooltip:TL,grid:{top:15,right:15,bottom:25,left:45},
    xAxis:{type:"category",data:akeys,axisLabel:{color:"rgba(255,255,255,0.5)",fontSize:10}},
    yAxis:{type:"value",axisLabel:{color:"rgba(255,255,255,0.4)"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}}},
    legend:{textStyle:{color:"rgba(255,255,255,0.4)",fontSize:9},bottom:0},series:s3
  });
}

function initRi(){
  var ra=cats.map(function(c){return{name:c,rate:Math.round((catRet[c]||0)/catTot[c]*1000)/10,count:catRet[c]||0,total:catTot[c]}}).sort(function(a,b){return b.rate-a.rate});
  ch("c-ret-cat",{
    tooltip:{trigger:"axis",formatter:function(p){var d=p[0];return d.name+"<br/>退货率: "+d.value+"%<br/>退货: "+ra[d.dataIndex].count+"/"+ra[d.dataIndex].total}},
    grid:{top:15,right:10,bottom:15,left:60},
    xAxis:{type:"value",name:"%",axisLabel:{color:"rgba(255,255,255,0.4)"}},
    yAxis:{type:"category",data:ra.map(function(r){return r.name}).reverse(),axisLabel:{color:"#e0e6ed",fontSize:10}},
    series:[{type:"bar",data:ra.map(function(r){return r.rate}).reverse(),itemStyle:{color:function(p){var v=p.value;if(v>10)return"#ff4757";if(v>7)return"#ff6b6b";if(v>5)return"#feca57";return C3}},barWidth:16,label:{show:true,position:"right",formatter:"{c}%",color:"rgba(255,255,255,0.6)",fontSize:10}}]
  });
  ch("c-ret-monthly",{
    tooltip:TL,grid:{top:15,right:15,bottom:25,left:50},
    xAxis:{type:"category",data:mons.map(function(m){return m.substring(5)+"月"}),axisLabel:{color:"#e0e6ed"}},
    yAxis:{type:"value",name:"%",axisLabel:{color:"rgba(255,255,255,0.4)",formatter:"{value}%"},splitLine:{lineStyle:{color:"rgba(255,255,255,0.03)"}},max:15},
    series:[{type:"line",data:mons.map(function(m){var t=mret[m];return Math.round(t.r/t.t*1000)/10}),smooth:true,symbol:"circle",symbolSize:8,lineStyle:{color:C1,width:3,shadowBlur:10,shadowColor:"rgba(255,107,107,0.4)"},areaStyle:{color:{type:"linear",x:0,y:0,x2:0,y2:1,colorStops:[{offset:0,color:"rgba(255,107,107,0.3)"},{offset:1,color:"rgba(255,107,107,0.01)"}]}},itemStyle:{color:C1},markLine:{silent:true,data:[{yAxis:__RETURN_RATE__,label:{formatter:"均值 __RETURN_RATE__%",color:"#feca57"},lineStyle:{color:"#feca57",type:"dashed"}}]}}]
  });
  var cl=__CORR_LABELS__;
  var cd=__CORR_DATA__;
  var cs=[];
  for(var i=0;i<cl.length;i++){for(var j=0;j<i;j++){cs.push([j,i,cd[i][j]]);}}
  ch("c-corr",{
    tooltip:{formatter:function(p){return cl[p.data[0]]+" x "+cl[p.data[1]]+"<br/>r = "+p.data[2].toFixed(2)}},
    grid:{top:15,right:15,bottom:55,left:70},
    xAxis:{type:"category",data:cl,axisLabel:{color:"rgba(255,255,255,0.5)",fontSize:10,rotate:30},position:"bottom"},
    yAxis:{type:"category",data:cl,axisLabel:{color:"rgba(255,255,255,0.5)",fontSize:10}},
    visualMap:{min:-1,max:1,calculable:true,orient:"horizontal",left:"center",bottom:10,inRange:{color:["#48dbfb","#1a2744","#ff6b6b"]},textStyle:{color:"rgba(255,255,255,0.4)"}},
    series:[{type:"heatmap",data:cs,label:{show:true,formatter:function(p){return p.data[2].toFixed(2)},fontSize:11},emphasis:{itemStyle:{shadowBlur:10,shadowColor:"rgba(0,0,0,0.5)"}}}]
  });
}

initPage("overview");
</script></body></html>"""


# ============================================================
# 数据加载 & JSON 序列化
# ============================================================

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
    """将 DataFrame 转为 JSON 字符串，处理 NaN/时间戳"""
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
            elif isinstance(v, pd.Timestamp):
                v = str(v)
            r[col] = v
        records.append(r)
    return json.dumps(records, ensure_ascii=False)


def build_dashboard(data_path, output_path):
    """生成多页赛博大屏 HTML"""
    print(f'📂 加载数据: {data_path}')
    df = load_data(data_path)

    # 预处理
    if '下单时间' in df.columns:
        df['下单时间'] = pd.to_datetime(df['下单时间'], errors='coerce')
    if '月份' not in df.columns and '下单时间' in df.columns:
        df['月份'] = df['下单时间'].dt.to_period('M').astype(str)
    if '客户评分' in df.columns:
        df['客户评分'] = df['客户评分'].fillna(3).astype(int)
    if '支付方式' in df.columns:
        df['支付方式'] = df['支付方式'].fillna('未知')
    if '客户城市' in df.columns:
        df['客户城市'] = df['客户城市'].fillna('未知')

    n = len(df)
    total_rev = float(df['实际金额'].sum()) / 10000
    avg_order = float(df['实际金额'].mean())
    return_rate = float(df['是否退货'].mean() * 100) if '是否退货' in df.columns else 0.0

    # 数值列相关性
    num_cols = ['单价', '数量', '原价', '折扣率', '实际金额', '客户评分', '城市等级']
    available_num_cols = [c for c in num_cols if c in df.columns]
    if available_num_cols:
        corr_df = df[available_num_cols].corr().round(2)
        corr_labels = json.dumps(available_num_cols, ensure_ascii=False)
        corr_data = json.dumps(corr_df.values.tolist())
    else:
        corr_labels = '[]'
        corr_data = '[]'

    # 数据转 JSON
    data_json = df_to_json(df)

    # 摘要数据
    city_count = df['客户城市'].nunique() if '客户城市' in df.columns else 0
    prov_count = df['省份'].nunique() if '省份' in df.columns else 0
    cat_count = df['品类'].nunique() if '品类' in df.columns else 0
    prod_count = df['产品名称'].nunique() if '产品名称' in df.columns else 0

    print(f'  记录数: {n} | 总营收: ¥{total_rev:.1f}万 | 客单价: ¥{avg_order:,.0f} | 退货率: {return_rate:.1f}%')

    # 替换占位符
    html = HTML_TEMPLATE
    html = html.replace('__DATA_JSON__', data_json)
    html = html.replace('__N__', str(n))
    html = html.replace('__TOTAL_REV__', f'{total_rev:.1f}')
    html = html.replace('__AVG_ORDER__', f'{avg_order:,.0f}')
    html = html.replace('__RETURN_RATE__', f'{return_rate:.1f}')
    html = html.replace('__CITY_COUNT__', str(city_count))
    html = html.replace('__PROV_COUNT__', str(prov_count))
    html = html.replace('__CAT_COUNT__', str(cat_count))
    html = html.replace('__PROD_COUNT__', str(prod_count))
    html = html.replace('__CORR_LABELS__', corr_labels)
    html = html.replace('__CORR_DATA__', corr_data)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    size_kb = os.path.getsize(output_path) // 1024
    print(f'✅ 大屏已生成: {output_path} ({size_kb} KB)')
    print(f'   双击打开即可查看（无需数据文件，数据已嵌入 HTML）')


def main():
    ap = argparse.ArgumentParser(
        description='多模块分页赛博朋克大屏生成器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python build_multipage_dashboard.py 销售数据.csv 大屏.html
  python build_multipage_dashboard.py 数据.xlsx output/看板.html

生成 6 个标签页的交互看板:
  1.📊 总览    2.🏙️ 城市分析  3.📦 品类分析
  4.📈 趋势    5.👥 客户画像  6.⚠️ 退货风险

模板固定，每次只需换 CSV 数据即可。
        ''')
    ap.add_argument('data_path', help='数据文件路径（CSV/Excel）')
    ap.add_argument('output', nargs='?', help='输出 HTML 路径（默认同目录同名_dashboard.html）')
    args = ap.parse_args()

    if not os.path.exists(args.data_path):
        print(f'❌ 文件不存在: {args.data_path}')
        sys.exit(1)

    out = args.output
    if not out:
        base = os.path.splitext(args.data_path)[0]
        out = f'{base}_multipage.html'

    build_dashboard(args.data_path, out)


if __name__ == '__main__':
    main()
