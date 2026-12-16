# -*- coding: utf-8 -*-
import re

p = '07_临时/留痕_2026-12-09_新闻早报.md'
s = open(p, encoding='utf-8').read()

s = re.sub(r'\| 本窗口必采清单共 n 条 \| _+ 条 \|', '| 本窗口必采清单共 n 条 | 35 条 |', s)
s = re.sub(r'\| 稿中已见报 n 条 \| _+ 条 \|', '| 稿中已见报 n 条 | 35 条 |', s)
s = re.sub(r'\| 未进稿的条目及理由 \| _+（无则写「无」） \|',
           '| 未进稿的条目及理由 | 无（差集报出的通信网推进会、新能源车零售、乘联数据均已在12-08晚报见报） |', s)

s = s.replace('| 必采九类判定是否有误判 | ☐ 无', '| 必采九类判定是否有误判 | ☑ 无')
s = s.replace('| 科技三线归线是否正确 | ☐ 正确', '| 科技三线归线是否正确 | ☑ 正确')
s = s.replace('☐ 已核（n 条见报 n 条）', '☑ 已核（35 条见报 35 条）')

L = s.split('\n')
for i, ln in enumerate(L):
    if '[ ] 没有把' in ln or '[ ] 厂商参数均冠' in ln:
        L[i] = ln.replace('- [ ]', '- [x]')
s = '\n'.join(L)

open(p, 'w', encoding='utf-8').write(s)

t = open(p, encoding='utf-8').read()
for k in ['35 条 |', '☑ 无', '☑ 正确', '☑ 已核（35 条见报 35 条）']:
    print(('OK  ' if k in t else 'MISS'), k)
print('剩余 - [ ]:', t.count('- [ ]'))