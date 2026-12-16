# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **ITER首个诊断屏蔽模块完成制造并交付'
assert s.count(anchor) == 1
new = '- **DeepSeek入股具身智能企业并开放相关岗位招聘，大模型公司集体押注物理AI**：DeepSeek官网挂出多模态理解、Agent数据策略、AGI研究等具身方向岗位；投资端新增为上海温宇瓦力科技股东，此前已出资1.408亿元参与宇树科技IPO战略配售。MiniMax、月之暗面亦在招募具身智能人才。产业端，马斯克在12月4日股东大会上预计Optimus于2027年四季度前后规模化生产、目标年产能100万台。（来源：[东方财富](https://finance.eastmoney.com/a/202612083949905034.html)｜12月8日12:17）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
