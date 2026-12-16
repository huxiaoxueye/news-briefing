# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **中国大模型周调用量连续32周领跑全球**'
assert s.count(anchor) == 1
new = '- **ITER首个诊断屏蔽模块完成制造并交付，核心封堵盖板焊接由中油一建承担**：该模块为ITER装置窗口插件的核心组件，集高精度定位、中子屏蔽、冷却与烘烤功能于一体。消息带动可控核聚变板块盘中异动，兰石重装、合锻智能、王子新材直线涨停，中洲特材、西部超导、中国核建大涨。（来源：[东方财富·券商中国](https://finance.eastmoney.com/a/202612083949898359.html)｜12月8日11:47）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
