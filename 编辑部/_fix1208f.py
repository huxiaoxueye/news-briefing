# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
old = '产业端，马斯克在12月4日股东大会上预计Optimus于2027年四季度前后规模化生产、目标年产能100万台。'
new = '产业端，马斯克在近期股东大会上预计Optimus于2027年四季度前后规模化生产、目标年产能100万台。'
assert s.count(old) == 1
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('fixed B window')
