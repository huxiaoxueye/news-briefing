# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
old1 = '**A股三大指数集体收涨，沪指涨0.90%报3632.99点，创业板指涨1.96%。** 科创50涨3.07%，超5100只个股上涨，半日成交9682亿元。'
new1 = '**A股三大指数齐涨，沪指涨0.90%报3632.99点，创业板指涨1.96%。** 科创50涨3.07%，超5100只个股上涨，半日成交9682亿元。'
old2 = '**前11个月进出口49.8万亿元，同比增20.8%；11月单月增27.8%。** 出口28.87万亿元增18.1%，进口20.93万亿元增24.6%。'
new2 = '**前11个月进出口49.8万亿元，同比增20.8%；11月增27.8%。** 出口28.87万亿元增18.1%，进口20.93万亿元增24.6%。'
a = s.count(old1); b = s.count(old2)
print('hit1', a, 'hit2', b)
assert a == 1 and b == 1
s = s.replace(old1, new1).replace(old2, new2)
io.open(p, 'w', encoding='utf-8').write(s)
# 回读校验
t = io.open(p, encoding='utf-8').read()
for line in t.split('\n'):
    if line.startswith('1. **A股三大指数齐涨') or line.startswith('2. **前11个月进出口'):
        core = line.split('（[')[0]
        print(len(core.replace('*','')), core[:40])
