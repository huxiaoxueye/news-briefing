# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **英伟达股东起诉董事会，指其在独立调查未完成时恢复黄仁勋CEO职务**'
assert s.count(anchor) == 1
new = '- **英伟达财务团队预计周三提交10-Q季度财报文件，调整内容或含风险披露项**：此前公司已因内控重大缺陷延期申报，市场关注本次文件对治理问题的表述。提交时点落在本周美联储议息与11月CPI公布窗口内，与股东诉讼形成叠加关注。（来源：[东方财富·财联社](https://finance.eastmoney.com/a/202612083949902886.html)｜12月8日12:08）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
