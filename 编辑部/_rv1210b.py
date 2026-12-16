# -*- coding: utf-8 -*-
import io, re

P = '07_临时/日复盘卡_2026-12.md'
s = io.open(P, encoding='utf-8').read()

row = (
    '| 2026-12-10 午报 | **1/1（12:29:42 finish 推送成功 HTTP 200，较准点早 18 秒，在 10 分钟硬线内；'
    '`--status` 返回码 0。四轮 stage（12:05:27／12:07:29／12:12:16／12:14:08）＋四轮站点部署，均早于准点）** | 1/1 | '
    '0／0（机检 A0/B0；63/63 唯一链接返回 200、内容确认 59/63，4 条巨潮 PDF 已逐份验 application/pdf；'
    '正文 64 条、速览 8 条、来源标注 64 处、链接 73（唯一 63）、16250 字） |'
)

anchor = '| 2026-12-10 早报 |'
i = s.find(anchor)
assert i > 0, 'MISS early row'
# 插入到该行之后（该行以 \n 结束）
j = s.find('\n', i)
s = s[:j + 1] + row + '\n' + s[j + 1:]

io.open(P, 'w', encoding='utf-8').write(s)

t = io.open(P, encoding='utf-8').read()
for line in t.split('\n'):
    if line.startswith('| 2026-12-10 午报'):
        print('已插入 ✓')
    if line.startswith('| **累计（12月）') or line.startswith('| 累计（12月）'):
        print('累计行需重算:', line[:80])