# -*- coding: utf-8 -*-
import io, re
p = r'C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-01.md'
raw = io.open(p, encoding='utf-8').read()
lines = raw.replace('\r\n', '\n').split('\n')
rows = []
for line in lines:
    if not line.startswith('- **'):
        continue
    if '（来源' not in line:
        continue
    m = re.match(r'- \*\*(.+?)\*\*[：:](.*?)(（来源.*)?$', line)
    if not m:
        continue
    title = m.group(1)
    body = m.group(2)
    tot = len(title) + len(body)
    rows.append((tot, title, body))
rows.sort(reverse=True)
for tot, t, b in rows[:22]:
    print(tot, '|', t[:26], '| chars body', len(b))