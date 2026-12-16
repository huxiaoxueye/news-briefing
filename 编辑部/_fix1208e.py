# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
old = '沪指涨0.90%报3632.99点，创业板指涨1.96%。** 科创50涨3.07%，超5100只个股上涨，半日成交9682亿元。'
new = '沪指涨0.9%报3632.99点，创业板指涨1.96%。** 科创50涨3.07%，超5100只个股上涨，半日成交9682亿元。'
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
t = io.open(p, encoding='utf-8').read()
for line in t.split('\n'):
    if line.startswith('1. **A股三大指数'):
        core = line.split('（[')[0].replace('*','')
        print(len(core))
