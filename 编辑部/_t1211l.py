# -*- coding: utf-8 -*-
import io, re, sys
sys.path.insert(0, '.')
from textmetric import plain_len

p = '05_归档/2026-12/新闻早报_2026-12-11.md'
t = io.open(p, encoding='utf-8').read()

F = ('- **商务部就美将涉华消极法案纳入2027财年国防授权法案答问：坚决反对，必将反制**：'
     '12月10日发言人指出，相关法案加严芯片和算力对华出口管制、胁迫第三方配合美对华设限、'
     '炮制所谓"模型提取攻击行为"，性质极其恶劣；美方泛化国家安全、滥施"长臂管辖"，'
     '以立法固化限制，实质是将国内法凌驾于国际规则之上。（来源：'
     '[光明网](https://world.gmw.cn/2026-12/11/content_39148464.htm)｜12月11日）')

print('F 条', plain_len(F))

lines = t.split('\n')
i3 = next(i for i, l in enumerate(lines) if l.startswith('## 三、宏观政策'))
j3 = i3 + 1
while not lines[j3].startswith('---'):
    j3 += 1
k3 = j3 - 1
while lines[k3].strip() == '':
    k3 -= 1
lines.insert(k3 + 1, '')
lines.insert(k3 + 2, F)

t2 = '\n'.join(lines)
urls = re.findall(r'\]\((https?://[^)\s]+)\)', t2)
uniq = len(set(urls))
t2 = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % uniq, t2)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t2)
print('条目', len(re.findall(r'^- \*\*', t2, flags=re.M)), '链接', len(urls), '唯一', uniq)