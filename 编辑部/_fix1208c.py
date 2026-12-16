# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()

old = '- **澳大利亚央行维持现金利率目标4.85%不变，符合预期**：为连续第二次按兵不动。声明未给出明确的前瞻指引，市场将其解读为在通胀回落与增长放缓之间保持观望。（来源：[东方财富](https://finance.eastmoney.com/a/202612083949891826.html)｜12月8日11:30）'
new = '- **澳洲联储维持政策利率4.85%不变，决议获一致通过**：符合市场预期，为连续第二次按兵不动。声明称委员会将继续采取必要措施使通胀回归目标水平，未给出明确前瞻指引，市场解读为在通胀回落与增长放缓之间保持观望。（来源：[东方财富](https://finance.eastmoney.com/a/202612083949899890.html)｜12月8日11:56）'
assert old in s, 'aus'
s = s.replace(old, new)

anchor = '- **松发股份证券简称自12月11日起变更为'
add = '- **智界汽车第20万台车辆在智界超级工厂交付**：该品牌由华为与奇瑞联合打造，第20万台下线标志其产能与交付节奏进入新的量产阶段。公司未披露当月交付量与在手订单规模。（来源：[东方财富](https://finance.eastmoney.com/a/202612083949899558.html)｜12月8日11:54）\n\n'
assert anchor in s, 'anchor'
s = s.replace(anchor, add + anchor, 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('done')
