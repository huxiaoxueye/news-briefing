# -*- coding: utf-8 -*-
import io, re, sys
sys.path.insert(0, '.')
from textmetric import plain_len

p = '05_归档/2026-12/新闻早报_2026-12-11.md'
t = io.open(p, encoding='utf-8').read()

A = ('- **新加坡樟宜机场集团遭网络攻击，约170万名乘客护照信息外泄**：集团12月10日声明，'
     '一个云端计算环境12月6日遭未经授权访问，该环境用于运行辅助系统，机场关键系统未受影响；'
     '初步调查未涉及信用卡或银行账户资料，已隔离受影响系统并通报有关当局。航班运作正常，'
     '飞行安全与旅客出行未受影响。（来源：[央视新闻·腾讯新闻](https://news.qq.com/rain/a/20261210A0DXUB00)｜12月10日）')

B = ('- **宝利国际拟3.14亿元取得创凯智能60.42%股权，切入光通信装备**：公司12月10日公告，'
     '以现金2.14亿元受让张海军、无锡创必晟所持创凯智能51%股权，另以1亿元增资，'
     '合计3.142亿元取得交易完成后60.4231%股权，标的纳入合并报表。'
     '创凯智能主产贴片机、测量设备、分选机，客户覆盖中际旭创、光迅科技等。（来源：'
     '[上海证券报·中国证券网](https://www.cnstock.com/commonDetail/841166)｜12月10日）')

for name, s in (('樟宜', A), ('宝利', B)):
    print(name, plain_len(s))

lines = t.split('\n')

# 国际新闻：插在 "## 九、国际新闻" 段的最后一条之后（即 --- 之前）
i9 = next(i for i, l in enumerate(lines) if l.startswith('## 九、国际新闻'))
j = i9 + 1
while not lines[j].startswith('---'):
    j += 1
# 回退到该段最后一个非空行
k = j - 1
while lines[k].strip() == '':
    k -= 1
lines.insert(k + 1, '')
lines.insert(k + 2, A)

# 公司新闻：插在 "## 七、公司新闻" 段最后一条之后
i7 = next(i for i, l in enumerate(lines) if l.startswith('## 七、公司新闻'))
j7 = i7 + 1
while not lines[j7].startswith('---'):
    j7 += 1
k7 = j7 - 1
while lines[k7].strip() == '':
    k7 -= 1
lines.insert(k7 + 1, '')
lines.insert(k7 + 2, B)

t2 = '\n'.join(lines)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t2)
print('条目数', len(re.findall(r'^- \*\*', t2, flags=re.M)))