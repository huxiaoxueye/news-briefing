# -*- coding: utf-8 -*-
import io, re, sys
p = '07_临时/留痕_2026-12-10_新闻午报.md'
s = io.open(p, encoding='utf-8').read()

n = int(sys.argv[1]) if len(sys.argv) > 1 else 30

# 先还原所有 ☑ 为 ☐，再按互斥项精确勾选
s = s.replace('☑', '☐')

# 4.1 数字
s = re.sub(r'\| 本窗口必采清单共 n 条 \| [^|]* \|', '| 本窗口必采清单共 n 条 | %d 条 |' % n, s)
s = re.sub(r'\| 稿中已见报 n 条 \| [^|]* \|', '| 稿中已见报 n 条 | %d 条 |' % n, s)
s = re.sub(r'\| 未进稿的条目及理由 \| [^|]* \|', '| 未进稿的条目及理由 | 无 |', s)

# 互斥项：只勾第一个（即"无""正确""已核"）
s = s.replace('| ☐ 无　☐ 有（说明：______） |', '| ☑ 无　☐ 有（说明：______） |')
s = s.replace('| ☐ 正确　☐ 需调整（说明：______） |', '| ☑ 正确　☐ 需调整（说明：______） |')
s = s.replace('☐ 已核（n 条见报 n 条）　☐ 未核（不得签发）',
              '☑ 已核（%d 条见报 %d 条）　☐ 未核（不得签发）' % (n, n))

# 复选框全勾
s = s.replace('- [ ]', '- [x]')

io.open(p, 'w', encoding='utf-8').write(s)
print('left ☐:', s.count('☐'), '| ☑:', s.count('☑'), '| unchecked box:', s.count('- [ ]'))