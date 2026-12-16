# -*- coding: utf-8 -*-
import io
p = '07_临时/日复盘卡_2026-12.md'
s = io.open(p, encoding='utf-8').read()
line = '| 2026-12-08 午报 | 待填 | 1/1 | 待填 |\n'
# 插到表格末尾：找最后一条 12-07 晚报行
anchor = '| 2026-12-07 晚报 |'
idx = s.find(anchor)
assert idx > 0
end = s.find('\n', idx) + 1
s = s[:end] + line + s[end:]
io.open(p, 'w', encoding='utf-8').write(s)
print('inserted')
for l in s.split('\n'):
    if '2026-12-08 午报' in l: print(l)
