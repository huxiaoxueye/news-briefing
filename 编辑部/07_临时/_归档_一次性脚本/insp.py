# -*- coding: utf-8 -*-
import io, re
p = r'C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-01.md'
s = io.open(p, encoding='utf-8').read()
for line in s.split('\n'):
    m = re.match(r'- \*\*(.+?)\*\*[：:](.*)$', line)
    if m and '（来源' in line:
        b = m.group(2).split('（来源')[0]
        tot = len(m.group(1)) + len(b)
        if tot > 200:
            sents = [x for x in re.split(r'(?<=。)', b) if x.strip()]
            print(tot, '|', m.group(1)[:24])
            print('   末句:', sents[-1][:70])