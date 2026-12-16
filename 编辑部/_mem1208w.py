# -*- coding: utf-8 -*-
import io
p = '07_临时/日复盘卡_2026-12.md'
s = io.open(p, encoding='utf-8').read()

old_cum = s[s.index('| **累计（12月）** | **13/21**'):]
old_cum = old_cum[:old_cum.index('\n')]

new_row = ('| 2026-12-08 晚报 | **__STATUS__** | 1/1 | 0／0（机检 A0/B0；49/49 唯一链接全 200、内容确认 49/49、待复核 0、假活链 0；'
           '10/10 节、速览 8 条、正文 53 条、来源标注 53 处、12,520 字） |')

new_cum = old_cum.replace('**13/21**', '**14/22**').replace('**13/27**', '**14/28**')
new_cum = new_cum.replace('、12/26→13/27。',
                          '、12/26→13/27；2026-12-08 21:0X 再补 12-08 晚报一行，13/21→14/22、13/27→14/28。')

s = s.replace(old_cum + '\n', new_row.replace('__STATUS__', '待填') + '\n' + new_cum + '\n')
io.open(p, 'w', encoding='utf-8').write(s)
print('rows ok')
for l in s.split('\n'):
    if '2026-12-08 晚报' in l or '累计（12月）' in l:
        print(l[:150])