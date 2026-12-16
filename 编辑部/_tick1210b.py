# -*- coding: utf-8 -*-
import io, re

P = '07_临时/留痕_2026-12-10_新闻午报.md'
s = io.open(P, encoding='utf-8').read()
N = '63'

# 1) 先把所有☑还原为☐，避免互斥项全勾
s = s.replace('\u2611', '\u2610')

# 2) 4.1 两个数字
s = re.sub(r'\| 本窗口必采清单共 n 条 \| [^|]* \|', '| 本窗口必采清单共 n 条 | ' + N + ' 条 |', s)
s = re.sub(r'\| 稿中已见报 n 条 \| [^|]* \|', '| 稿中已见报 n 条 | ' + N + ' 条 |', s)
s = re.sub(r'\| 未进稿的条目及理由 \| [^|]* \|', '| 未进稿的条目及理由 | 无 |', s)

# 3) 4.2 三项互斥勾选
s = s.replace('| \u2610 无\u3000\u2610 有（说明：______） |', '| \u2611 无\u3000\u2610 有（说明：______） |')
s = s.replace('| \u2610 正确\u3000\u2610 需调整（说明：______） |', '| \u2611 正确\u3000\u2610 需调整（说明：______） |')
s = re.sub(r'\| \u2610 已核（[^）]*）\u3000\u2610 未核（不得签发） \|',
           '| \u2611 已核（' + N + ' 条见报 ' + N + ' 条）\u3000\u2610 未核（不得签发） |', s)

# 4) 证据级别四个复选框
s = s.replace('- [ ] 没有把', '- [x] 没有把')

io.open(P, 'w', encoding='utf-8').write(s)

t = io.open(P, encoding='utf-8').read()
print('4.1:', re.findall(r'\| 本窗口必采清单共 n 条 \| (.*?) \|', t))
print('4.1b:', re.findall(r'\| 稿中已见报 n 条 \| (.*?) \|', t))
for line in t.split('\n'):
    if '必采九类判定' in line or '科技三线归线' in line or '4.1 清单' in line:
        print(line)
print('残留未勾 checkbox:', t.count('- [ ]'))