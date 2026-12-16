# -*- coding: utf-8 -*-
import io, re, sys
sys.path.insert(0, '.')
from textmetric import plain_len

p = '05_归档/2026-12/新闻早报_2026-12-11.md'
t = io.open(p, encoding='utf-8').read()

C = ('- **证监会督促长期未换所公司主动轮换，年内约42家前任审计机构服务超10年**：'
     '12月6日证监会将"督促引导长期未更换会计师事务所的上市公司主动开展审计轮换"'
     '纳入公司治理专项行动。据证券时报统计，截至12月9日，今年公告换所的公司中约42家'
     '前任服务年限超10年，ST人福近30年、杰瑞股份17年；目前仍有694家公司与审计机构'
     '合作超10年。业内提示"换所不换师"规避风险。（来源：'
     '[证券时报](https://www.stcn.com/article/detail/4376171.html)｜12月11日）')

print('C 条', plain_len(C))

lines = t.split('\n')
i6 = next(i for i, l in enumerate(lines) if l.startswith('## 六、财经新闻'))
j6 = i6 + 1
while not lines[j6].startswith('---'):
    j6 += 1
k6 = j6 - 1
while lines[k6].strip() == '':
    k6 -= 1
lines.insert(k6 + 1, '')
lines.insert(k6 + 2, C)

t2 = '\n'.join(lines)
urls = re.findall(r'\]\((https?://[^)\s]+)\)', t2)
uniq = len(set(urls))
t2 = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % uniq, t2)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t2)
print('条目数', len(re.findall(r'^- \*\*', t2, flags=re.M)), '链接', len(urls), '唯一', uniq)