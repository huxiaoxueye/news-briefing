# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **特朗普威胁：若政府停摆将撤离海外驻军并停止对乌援助**'
assert s.count(anchor) == 1
new = '- **美国以最高300%关税施压半导体厂商在美建厂，三星与SK海力士陷两难**：特朗普在台积电亚利桑那州Fab 5工厂奠基仪式上称在美建厂者未来两年或面临200%关税，随后暗示税率可能按行业升至300%。美国贸易代表办公室同步点名韩国半导体扶持政策构成不正当竞争，指三星与SK海力士占全球DRAM市场七成。（来源：[东方财富·财联社](https://finance.eastmoney.com/a/202612083949903391.html)｜12月8日12:09）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
