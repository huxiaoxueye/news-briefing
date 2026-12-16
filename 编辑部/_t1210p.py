# -*- coding: utf-8 -*-
import io, re

P = '05_归档/2026-12/新闻午报_2026-12-10.md'
s = io.open(P, encoding='utf-8').read()

m = re.search(r'- \*\*博通第四财季.*?\n', s)
assert m, 'MISS bcom'
new_bcom = (
    '- **博通第四财季营收354亿美元同比增97%，AI半导体收入增245%**：博通12月9日公布截至11月1日的第四财季业绩，'
    '收入354亿美元增97%、AI半导体收入增245%，均超分析师预期；2027财年AI收入指引上调至1250亿美元。'
    'CEO陈福阳称2027财年LPS机房配套基本锁定，晶圆、内存、基板均已纳入排产。'
    '（来源：[上海证券报·东方财富](https://finance.eastmoney.com/a/202612103952136040.html)｜12月10日10:40）\n'
)
s = s[:m.start()] + new_bcom + s[m.end():]
io.open(P, 'w', encoding='utf-8').write(s)
print('OK')