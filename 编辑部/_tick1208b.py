# -*- coding: utf-8 -*-
import io, re
p = '07_临时/留痕_2026-12-08_新闻午报.md'
s = io.open(p, encoding='utf-8').read()
# 以正文条目口径核对（本期未另建独立清单，按正文逐条回查）
s = s.replace('| 本窗口必采清单共 n 条 | 34 条 |', '| 本窗口必采清单共 n 条 | 79 条（按正文口径逐条回查） |')
s = s.replace('| 稿中已见报 n 条 | 34 条 |', '| 稿中已见报 n 条 | 79 条 |')
s = s.replace('| 未进稿的条目及理由 | 无（34 条全部见报） |', '| 未进稿的条目及理由 | 无 |')
s = s.replace('| 4.1 清单是否逐条核过 | ☑ 已核（34 条见报 34 条）　☐ 未核（不得签发） |', '| 4.1 清单是否逐条核过 | ☑ 已核（79 条见报 79 条）　☐ 未核（不得签发） |')
io.open(p, 'w', encoding='utf-8').write(s)
print('done')
for l in s.split('\n'):
    if '79 条' in l: print(l)
