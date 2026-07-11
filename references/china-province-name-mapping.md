# China Province Name Mapping for ECharts GeoJSON

## Critical: Use SHORT Names (not full names with suffixes)

The GeoJSON from `https://cdn.jsdelivr.net/npm/echarts/map/json/china.json` uses **short** names for provinces (e.g., "广东", "北京", "上海"), NOT the full names with administrative suffixes (e.g., "广东省", "北京市", "上海市").

Using full names will cause `echarts.registerMap` to silently fail — no JS error, no console warning, but the provinces will have no color/data.

## Complete City → Province (Short Name) Mapping Table

```javascript
var C2P = {
    '北京':'北京', '上海':'上海', '广州':'广东', '深圳':'广东',
    '东莞':'广东', '佛山':'广东', '珠海':'广东', '中山':'广东',
    '杭州':'浙江', '宁波':'浙江', '温州':'浙江', '金华':'浙江',
    '台州':'浙江', '嘉兴':'浙江', '绍兴':'浙江', '湖州':'浙江',
    '苏州':'江苏', '南京':'江苏', '无锡':'江苏', '常州':'江苏',
    '南通':'江苏', '徐州':'江苏', '扬州':'江苏', '镇江':'江苏',
    '盐城':'江苏', '淮安':'江苏',
    '成都':'四川', '绵阳':'四川', '德阳':'四川', '宜宾':'四川',
    '重庆':'重庆', '武汉':'湖北', '襄阳':'湖北', '宜昌':'湖北', '荆州':'湖北',
    '长沙':'湖南', '株洲':'湖南', '湘潭':'湖南', '岳阳':'湖南', '衡阳':'湖南',
    '西安':'陕西', '咸阳':'陕西', '宝鸡':'陕西',
    '青岛':'山东', '济南':'山东', '烟台':'山东', '潍坊':'山东', '临沂':'山东',
    '郑州':'河南', '洛阳':'河南',
    '天津':'天津', '沈阳':'辽宁', '大连':'辽宁',
    '厦门':'福建', '福州':'福建', '泉州':'福建', '漳州':'福建',
    '合肥':'安徽', '芜湖':'安徽', '昆明':'云南',
    '哈尔滨':'黑龙江', '石家庄':'河北', '保定':'河北', '唐山':'河北', '邯郸':'河北',
    '贵阳':'贵州', '遵义':'贵州',
    '南宁':'广西', '桂林':'广西', '柳州':'广西',
    '海口':'海南', '太原':'山西', '大同':'山西',
    '长春':'吉林', '兰州':'甘肃', '银川':'宁夏',
    '西宁':'青海', '拉萨':'西藏',
    '呼和浩特':'内蒙古', '包头':'内蒙古', '乌鲁木齐':'新疆',
    '南昌':'江西', '赣州':'江西', '九江':'江西',
    '澳门':'澳门', '香港':'香港'
};
```

## GeoJSON Feature Names vs Common Mistake

| GeoJSON Name | Wrong (don't use) |
|-------------|-------------------|
| 北京 | ❌ 北京市 |
| 天津 | ❌ 天津市 |
| 上海 | ❌ 上海市 |
| 重庆 | ❌ 重庆市 |
| 河北 | ❌ 河北省 |
| 山西 | ❌ 山西省 |
| 辽宁 | ❌ 辽宁省 |
| 吉林 | ❌ 吉林省 |
| 黑龙江 | ❌ 黑龙江省 |
| 江苏 | ❌ 江苏省 |
| 浙江 | ❌ 浙江省 |
| 安徽 | ❌ 安徽省 |
| 福建 | ❌ 福建省 |
| 江西 | ❌ 江西省 |
| 山东 | ❌ 山东省 |
| 河南 | ❌ 河南省 |
| 湖北 | ❌ 湖北省 |
| 湖南 | ❌ 湖南省 |
| 广东 | ❌ 广东省 |
| 海南 | ❌ 海南省 |
| 四川 | ❌ 四川省 |
| 贵州 | ❌ 贵州省 |
| 云南 | ❌ 云南省 |
| 陕西 | ❌ 陕西省 |
| 甘肃 | ❌ 甘肃省 |
| 青海 | ❌ 青海省 |
| 内蒙古 | ❌ 内蒙古自治区 |
| 广西 | ❌ 广西壮族自治区 |
| 西藏 | ❌ 西藏自治区 |
| 宁夏 | ❌ 宁夏回族自治区 |
| 新疆 | ❌ 新疆维吾尔自治区 |
| 香港 | ❌ 香港特别行政区 |
| 澳门 | ❌ 澳门特别行政区 |
| 台湾 | ✅ 台湾 (same) |

## All 34 Provinces (for 0-fill)

```javascript
var ALL_PROVINCES = [
    "北京","天津","上海","重庆",
    "河北","山西","辽宁","吉林","黑龙江",
    "江苏","浙江","安徽","福建","江西",
    "山东","河南","湖北","湖南",
    "广东","海南","四川","贵州","云南",
    "陕西","甘肃","青海",
    "台湾","内蒙古","广西","西藏","宁夏","新疆",
    "香港","澳门"
];
```

## Usage Pattern

```javascript
// Step 1: Aggregate data using short-name mapping
var pr = {};
DATA.forEach(function(d){
    var city = d['客户城市'];
    var prov = C2P[city] || city;  // city falls back to itself if not in map
    pr[prov] = (pr[prov]||0) + (d['实际金额']||0);
});

// Step 2: Build map data with all 34 provinces (0 for missing)
var mapData = ALL_PROVINCES.map(function(p){
    return {
        name: p,
        value: Math.round((pr[p]||0) / 10000 * 10) / 10  // 万元, 1 decimal
    };
});
```
