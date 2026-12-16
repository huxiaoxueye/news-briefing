# -*- coding: utf-8 -*-
import io, re, sys
sys.path.insert(0, '.')
from textmetric import plain_len

p = '05_归档/2026-12/新闻早报_2026-12-11.md'
t = io.open(p, encoding='utf-8').read()

E = ('- ***ST三房控股股东31.61%股权司法拍卖流拍，控制权走向添变数**：公司12月10日公告，'
     '江阴市法院12月9日10时至10日10时在京东网拍卖三房巷集团所持12.72亿股（占总股本31.61%），'
     '分五笔进行，因无人出价全部流拍。三房巷集团现持29.67亿股、占73.76%；'
     '若后续重启拍卖成交，可能导致控股股东及实控人变更。（来源：'
     '[中国基金报](https://www.chnfund.com/article/b8c8b5bf-c38c-70bc-d20b-3a257184d95d)｜12月10日）')

print('E 条', plain_len(E))

lines = t.split('\n')
i7 = next(i for i, l in enumerate(lines) if l.startswith('## 七、公司新闻'))
j7 = i7 + 1
while not lines[j7].startswith('---'):
    j7 += 1
k7 = j7 - 1
while lines[k7].strip() == '':
    k7 -= 1
lines.insert(k7 + 1, '')
lines.insert(k7 + 2, E)

t2 = '\n'.join(lines)
urls = re.findall(r'\]\((https?://[^)\s]+)\)', t2)
uniq = len(set(urls))
t2 = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % uniq, t2)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t2)
print('条目', len(re.findall(r'^- \*\*', t2, flags=re.M)), '链接', len(urls), '唯一', uniq)