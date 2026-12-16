# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **微软自研模型策略转向"快速跟进"'
assert s.count(anchor) == 1
new = '- **美国头部AI模型发现椭圆曲线密码学存在薄弱环节，Anthropic与OpenAI先后独立复现**：知情人士称Anthropic于10月率先发现、OpenAI在11月左右复现，两家公司上周末联合声明确认"各自独立发现部分互联网防护密码体系存在薄弱环节"。NSA与CISA称当前风险仍可控，未对日常互联网流量构成直接广泛威胁；应NSA要求，OpenAI、Anthropic与谷歌已暂停敏感密码学研究工作。（来源：[东方财富·财联社](https://finance.eastmoney.com/a/202612083949904239.html)｜12月8日12:09）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
