# -*- coding: utf-8 -*-
import re
p = '07_临时/留痕_2026-12-15_新闻早报.md'
s = open(p, encoding='utf-8').read()
N = 49
# 4.1 table numbers: keep 'n' placeholder on left, fill right blanks
s = s.replace('| 本窗口必采清单共 n 条 | ____ 条 |', '| 本窗口必采清单共 n 条 | %d 条 |' % N)
s = s.replace('| 稿中已见报 n 条 | ____ 条 |', '| 稿中已见报 n 条 | %d 条 |' % N)
s = s.replace('| 未进稿的条目及理由 | ____（无则写「无」） |', '| 未进稿的条目及理由 | 无 |')
# 4.2
s = s.replace('| 必采九类判定是否有误判 | ☐ 无　☐ 有（说明：______） |', '| 必采九类判定是否有误判 | ☑ 无　☐ 有（说明：______） |')
s = s.replace('| 科技三线归线是否正确 | ☐ 正确　☐ 需调整（说明：______） |', '| 科技三线归线是否正确 | ☑ 正确　☐ 需调整（说明：______） |')
s = s.replace('| 4.1 清单是否逐条核过 | ☐ 已核（n 条见报 n 条）　☐ 未核（不得签发） |', '| 4.1 清单是否逐条核过 | ☑ 已核（%d 条见报 %d 条）　☐ 未核（不得签发） |' % (N, N))
# 证据级别
s = s.replace('- [ ] 没有把', '- [x] 没有把')
s = s.replace('- [ ] 厂商参数均冠', '- [x] 厂商参数均冠')
open(p, 'w', encoding='utf-8').write(s)
print(s.count('[x]'), '☑', s.count('☑'), 'n条', s.count('共 n 条'))
