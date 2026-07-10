#!/usr/bin/env python3
"""Comprehensive test data generator for data-analysis skill.
Produces 16-column realistic sales dataset.

Usage: python generate_test_data.py [row_count] [output_path]
Example: python generate_test_data.py 2000 ./my_data.csv
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random, sys, os

np.random.seed(42)
random.seed(42)

CITIES = {
    '北京':{'p':'华北','t':1}, '上海':{'p':'华东','t':1}, '深圳':{'p':'华南','t':1},
    '广州':{'p':'华南','t':1}, '杭州':{'p':'华东','t':1.5}, '成都':{'p':'西南','t':1.5},
    '武汉':{'p':'华中','t':1.5}, '南京':{'p':'华东','t':1.5}, '重庆':{'p':'西南','t':1.5},
    '西安':{'p':'西北','t':2}, '苏州':{'p':'华东','t':1.5}, '长沙':{'p':'华中','t':2},
    '郑州':{'p':'华中','t':2}, '东莞':{'p':'华南','t':2}, '青岛':{'p':'华东','t':1.5},
    '沈阳':{'p':'东北','t':2},
}
CITY_WEIGHTS = [0.15,0.13,0.10,0.08,0.07,0.06,0.05,0.05,0.05,0.05,0.04,0.04,0.04,0.03,0.03,0.03]

PRODUCTS = {
    '智能手机':{'c':'电子产品','p':(1999,8999),'q':(1,3)},
    '笔记本电脑':{'c':'电子产品','p':(3499,15999),'q':(1,2)},
    '平板电脑':{'c':'电子产品','p':(1499,6999),'q':(1,3)},
    '耳机音箱':{'c':'电子产品','p':(99,2999),'q':(1,5)},
    '智能穿戴':{'c':'电子产品','p':(199,3999),'q':(1,4)},
    '男装上衣':{'c':'服装','p':(89,1299),'q':(1,5)},
    '女装连衣裙':{'c':'服装','p':(129,1999),'q':(1,4)},
    '运动鞋':{'c':'服装','p':(199,1599),'q':(1,3)},
    '休闲裤':{'c':'服装','p':(99,899),'q':(1,6)},
    '羽绒服':{'c':'服装','p':(299,2999),'q':(1,3)},
    '生鲜水果':{'c':'食品','p':(9,299),'q':(1,20)},
    '零食饮料':{'c':'食品','p':(5,199),'q':(1,30)},
    '茶叶咖啡':{'c':'食品','p':(29,999),'q':(1,10)},
    '沙发':{'c':'家居','p':(999,7999),'q':(1,2)},
    '床垫':{'c':'家居','p':(599,4999),'q':(1,2)},
    '灯具':{'c':'家居','p':(39,1999),'q':(1,5)},
    '厨房用品':{'c':'家居','p':(19,899),'q':(1,8)},
    '文学小说':{'c':'图书','p':(15,89),'q':(1,10)},
    '科技图书':{'c':'图书','p':(29,199),'q':(1,8)},
    '童书绘本':{'c':'图书','p':(9,129),'q':(1,12)},
    '跑步机':{'c':'运动户外','p':(999,6999),'q':(1,2)},
    '瑜伽用品':{'c':'运动户外','p':(19,399),'q':(1,10)},
    '露营装备':{'c':'运动户外','p':(49,2999),'q':(1,5)},
    '自行车':{'c':'运动户外','p':(599,8999),'q':(1,2)},
}

MEMBERS = ['普通会员','银卡会员','金卡会员','钻石会员']
MEMBER_WEIGHTS = [0.50,0.25,0.15,0.10]
DISCOUNTS = [1.0, 0.95, 0.90, 0.85]

PAYMENTS = ['微信支付','支付宝','银行卡','货到付款','数字人民币']
PAY_WEIGHTS = [0.38,0.33,0.18,0.06,0.05]

AGE_GROUPS = ['18-24','25-34','35-44','45-59','60+']
AGE_WEIGHTS = [0.15,0.35,0.30,0.15,0.05]


def generate(row_count=1000, output_path=None):
    """Generate a comprehensive sales dataset with realistic patterns."""
    if output_path is None:
        output_path = f'sample_sales_data_{row_count}.csv'

    dates = [datetime(2024,1,1) + timedelta(
        days=random.randint(0,364), hours=random.randint(8,22), minutes=random.randint(0,59)
    ) for _ in range(row_count)]

    rows = []
    for i in range(row_count):
        city_name = random.choices(list(CITIES.keys()), weights=CITY_WEIGHTS)[0]
        product = random.choice(list(PRODUCTS.keys()))
        info = PRODUCTS[product]

        # Seasonal filtering
        month = dates[i].month
        if product == '羽绒服' and month not in [11,12,1,2]: continue
        if product == '生鲜水果' and month in [1,2]: continue

        price = random.randint(info['p'][0], info['p'][1])
        qty = random.randint(info['q'][0], info['q'][1])
        total = price * qty

        mi = random.choices(range(4), weights=MEMBER_WEIGHTS)[0]
        actual = round(total * DISCOUNTS[mi])

        base_rating = 3
        if actual > 5000: base_rating += 1
        if actual > 10000: base_rating += 1
        rating = max(1, min(5, int(base_rating + random.uniform(-1, 1.5))))

        # Higher return rate for cheap items, lower for expensive
        if actual < 100: return_prob = 0.15
        elif actual > 5000: return_prob = 0.04
        else: return_prob = 0.08
        returned = random.random() < return_prob

        rows.append({
            '订单号': f'ORD-{i+10001:05d}',
            '下单时间': dates[i].strftime('%Y-%m-%d %H:%M:%S'),
            '客户城市': city_name,
            '省份': CITIES[city_name]['p'],
            '城市等级': CITIES[city_name]['t'],
            '性别': random.choice(['男','女']),
            '年龄组': random.choices(AGE_GROUPS, weights=AGE_WEIGHTS)[0],
            '会员等级': MEMBERS[mi],
            '产品名称': product,
            '品类': info['c'],
            '单价': price,
            '数量': qty,
            '原价': total,
            '折扣率': DISCOUNTS[mi],
            '实际金额': actual,
            '支付方式': random.choices(PAYMENTS, weights=PAY_WEIGHTS)[0],
            '客户评分': rating,
            '是否退货': returned,
        })

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f'Generated: {len(df)} rows x {len(df.columns)} cols')
    print(f'Saved to:  {output_path}')
    return df


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1000
    out = sys.argv[2] if len(sys.argv) > 2 else None
    generate(n, out)
