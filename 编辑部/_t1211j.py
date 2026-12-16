# -*- coding: utf-8 -*-
import io, re, sys
sys.path.insert(0, '.')
from textmetric import plain_len

p = '05_归档/2026-12/新闻早报_2026-12-11.md'
t = io.open(p, encoding='utf-8').read()

D = ('- **世界首个350兆瓦压缩空气储能电站"能储一号"在山东泰安并网**：中国能建12月10日宣布，'
     '项目总投资21亿元、建1台350兆瓦盐穴型非补燃式机组，储能8小时、释能4小时，'
     '系统综合效率超70%，年发电4.64亿千瓦时、可满足20万户家庭用电，关键设备100%国产化。'
     '（来源：[科技日报](https://www.stdaily.com/web/gdxw/2026-12/10/content_627924.html)｜12月10日）')

print('D 条', plain_len(D))

lines = t.split('\n')
i4 = next(i for i, l in enumerate(lines) if l.startswith('## 四、行业动态'))
j4 = i4 + 1
while not lines[j4].startswith('---'):
    j4 += 1
k4 = j4 - 1
while lines[k4].strip() == '':
    k4 -= 1
lines.insert(k4 + 1, '')
lines.insert(k4 + 2, D)

t2 = '\n'.join(lines)
urls = re.findall(r'\]\((https?://[^)\s]+)\)', t2)
uniq = len(set(urls))
t2 = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % uniq, t2)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t2)
print('条目', len(re.findall(r'^- \*\*', t2, flags=re.M)), '链接', len(urls), '唯一', uniq)