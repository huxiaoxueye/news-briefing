# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **沪锡主力涨超4%报327050元/吨'
assert s.count(anchor) == 1
new = '- **AI金属板块盘中拉升，中洲特材涨超15%、有研粉材与图南股份涨超10%**：自然资源部数据显示，1至8月全国探矿权出让成交金额同比增长133.5%。机构观点认为AI产业链对上游材料的需求正向PCB、高性能电子铜箔、特种气体、液冷散热（氮化铝、人造金刚石）等细分环节扩散，其中PCB增长确定性较强、适配AI高端设备的电子铜箔仍处紧缺。（来源：[东方财富](https://finance.eastmoney.com/a/202612083949904743.html)｜12月8日12:15）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
