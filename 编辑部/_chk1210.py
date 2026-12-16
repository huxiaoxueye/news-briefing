# -*- coding: utf-8 -*-
import io, re
p = '05_归档/2026-12/新闻午报_2026-12-10.md'
s = io.open(p, encoding='utf-8').read()

# 提取速览行
sec1 = s.split('## 一、午报速览')[1].split('## 二、')[0]
skim = re.findall(r'^\d+\.\s+\*\*(.+?)\*\*', sec1, re.M)
# 提取正文条目标题
body = s.split('## 二、')[1].split('**声明**')[0]
titles = re.findall(r'^- \*\*(.+?)\*\*', body, re.M)

print('速览 %d 条' % len(skim))
for i, k in enumerate(skim, 1):
    # 关键词：取速览第一句的前若干字
    key = re.split(r'[，。；：]', k)[0]
    hit = [t for t in titles if key[:6] in t or t[:6] in k]
    print(('OK ' if hit else 'MISS') + ' %d. %s' % (i, key[:30]), '->', (hit[0][:26] if hit else 'NONE'))
print('\n正文条数', len(titles))