# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **ITER首个诊断屏蔽模块完成制造并交付'
assert s.count(anchor) == 1
new = '- **微软自研模型策略转向"快速跟进"，苏莱曼称有意比OpenAI、Anthropic落后两到三个月**：其判断是追求绝对前沿的代价过高，改以成本可控的跟进保持能力持续提升。同时透露计划以比现有规模大1000倍的算力训练模型。纳德拉此前亦称，微软目标不是每项任务都调用最强模型，而是按任务匹配算力与成本。（来源：[东方财富·第一财经](https://finance.eastmoney.com/a/202612083949901935.html)｜12月8日11:57）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
