# -*- coding: utf-8 -*-
import io, re

P = '05_归档/2026-12/新闻午报_2026-12-10.md'
s = io.open(P, encoding='utf-8').read()

anchor = '- **港股半日恒指微跌0.02%'
assert anchor in s, 'MISS hk anchor'

bj = (
    '- **北证50午盘涨2.50%报836.20点，北交所半日成交78.92亿元**：12月10日早盘收盘，北交所两大指数集体上涨，'
    '北证50涨2.50%报836.20点，北证专精特新涨2.49%报1503.98点，半日成交额78.92亿元。'
    '行业方面，专用设备制造业，计算机、通信和其他电子设备制造业，通用设备制造业上涨个股家数居前。'
    '（来源：[东方财富](https://finance.eastmoney.com/a/202612103952166328.html)｜12月10日11:53）\n\n'
)
s = s.replace(anchor, bj + anchor, 1)
io.open(P, 'w', encoding='utf-8').write(s)

t = io.open(P, encoding='utf-8').read()
for para in t.split('\n'):
    if para.startswith('- **北证50午盘'):
        print(len(re.sub(r'\s', '', re.sub(r'（来源：.*', '', para))), '字')
u = re.findall(r'https?://[^\s\)｜]+', t)
print('链接', len(u), '唯一', len(set(u)))