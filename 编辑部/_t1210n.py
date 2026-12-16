# -*- coding: utf-8 -*-
import io, re

P = '05_归档/2026-12/新闻午报_2026-12-10.md'
s = io.open(P, encoding='utf-8').read()

# 定位博通条整段替换
m = re.search(r'- \*\*博通第四财季.*?\n', s)
assert m, 'MISS bcom'
new_bcom = (
    '- **博通第四财季营收354亿美元同比增97%，AI半导体收入增245%**：博通当地时间12月9日公布截至11月1日的第四财季业绩，'
    '收入354亿美元、同比增长97%，AI半导体收入同比增245%，均超分析师预期；2027财年AI收入指引上调至1250亿美元，'
    '并授权至2027年末最高200亿美元回购。CEO陈福阳称2027财年LPS机房配套基本锁定，'
    '晶圆、内存、基板已纳入排产。（来源：[上海证券报·东方财富](https://finance.eastmoney.com/a/202612103952136040.html)｜12月10日10:40）\n'
)
s = s[:m.start()] + new_bcom + s[m.end():]

m2 = re.search(r'- \*\*国内金饰克价.*?\n', s)
assert m2, 'MISS gold'
new_gold = (
    '- **国内金饰克价全线涨破1141元，国际现货金银盘中同步大跌**：12月10日周大福足金报1141元/克涨10元、'
    '老凤祥1139元/克涨14元、周生生1136元/克涨10元，水贝金价964元/克；国内零售调价跟随上一交易日国际金价，'
    '与当日盘中存在时滞。同日现货黄金日内跌幅一度扩至2%报3756.06美元/盎司、现货白银跌4%报45.09美元/盎司，'
    '布油盘中跌破90美元／桶。（来源：[东方财富](https://finance.eastmoney.com/a/202612103952164919.html)、'
    '[东方财富](https://finance.eastmoney.com/a/202612103952099541.html)｜12月10日11:51／09:46）\n'
)
s = s[:m2.start()] + new_gold + s[m2.end():]

io.open(P, 'w', encoding='utf-8').write(s)

# 回读校验
t = io.open(P, encoding='utf-8').read()
for para in t.split('\n'):
    if para.startswith('- **博通第四财季') or para.startswith('- **国内金饰克价'):
        n = len(re.sub(r'\s', '', re.sub(r'（来源：.*', '', para)))
        print(n, '字 |', para[:30])
u = re.findall(r'https?://[^\s\)｜]+', t)
print('链接', len(u), '唯一', len(set(u)))