# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **财政部拟于12月9日发行600亿元贴现国债，期限91天**'
assert s.count(anchor) == 1
new = '- **工信部等五部门印发《乳制品产业提质升级指导意见》，到2030年奶源自给率稳定在70%以上**：规模以上企业稳定奶源比例达90%以上、关键功能基料自给率提升至50%左右；重点企业关键工序数控化率与数字化研发工具普及率超85%，单位产值二氧化碳排放降低20%左右。目标年营收超100亿元企业2至10家、超1000亿元企业2至3家，奶类人均年消费量达47公斤以上。（来源：[东方财富·财联社](https://finance.eastmoney.com/a/202612083949904082.html)｜12月8日12:10）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
