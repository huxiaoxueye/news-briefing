# -*- coding: utf-8 -*-
import io, re, sys

P = "05_归档/2026-12/新闻午报_2026-12-05.md"
s = io.open(P, encoding="utf-8").read()
o = len(s)

anchor = "- **顺丰回应子公司被暂停全军采购资格：已成立专项工作组、依规提交申诉**"
add = ("- **长安汽车与豪威集团签署战略合作框架协议，深化芯片产品应用与资本合作**："
       "12月4日双方签约，下一步将在芯片产品应用、产业链可持续发展、资本合作等重点领域深化协同。"
       "豪威集团同日披露拟以84.29亿元现金收购镭芯光电99.1671%股份，其CW-DFB激光器面向800G、1.6T光模块。"
       "（来源：[东方财富](https://finance.eastmoney.com/a/202612053948393926.html)｜12月5日12:09）\n\n")
if anchor not in s:
    print("MISS"); sys.exit(1)
s = s.replace(anchor, add + anchor, 1)

n = len(set(re.findall(r"\]\((http[^)]+)\)", s)))
s = re.sub(r"\d+条唯一链接", str(n) + "条唯一链接", s)

io.open(P, "w", encoding="utf-8").write(s)
print("ok orig=%d new=%d links=%d" % (o, len(s), n))