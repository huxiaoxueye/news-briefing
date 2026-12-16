# -*- coding: utf-8 -*-
import io, os, re
p = os.path.join(os.path.dirname(__file__), '..', '05_归档', '2026-12', '新闻午报_2026-12-03.md')
p = os.path.abspath(p)
s = io.open(p, encoding='utf-8').read()

old = '4. **中国特化集团组建落地，江南化工、北化股份实控人变更。** 两家公司今晨公告股份将无偿划转，民爆与化工板块十余只涨停。（[新华财经](https://www.cnfin.com/gs-lb/detail/20261203/4503679_1.html)｜12月3日）'
new = '4. **江南化工、北化股份实控人变更为中国特化集团。** 两家公司昨晚公告股份将无偿划转，今晨双双一字涨停报6.78元、24.74元。（[央广网](https://www.cnr.cn/jingji/ycbd/20261203/t20261203_527890987.shtml)｜12月3日）'
if old in s:
    s = s.replace(old, new)
else:
    print('MISS 速览4')

io.open(p, 'w', encoding='utf-8').write(s)

# 统计速览字数
m = re.search(r'## 一、午报速览\n(.*?)\n---', s, re.S)
for line in m.group(1).strip().split('\n'):
    line = line.strip()
    if not line:
        continue
    body = re.sub(r'（\[.*?）', '', line)
    body = re.sub(r'^\d+\.\s*', '', body)
    body = body.replace('**', '')
    print(len(body), line[:34])