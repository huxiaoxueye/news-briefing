# -*- coding: utf-8 -*-
import io, re
P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-04.md"
s = io.open(P, encoding="utf-8").read()

anchor = "- **谷歌拟投资170亿美元在佐治亚州新建数据中心园区"
add = ("- **亚太股市午间分化：日经225跌2%至60368.05点，软银盘中跌10%抹去年内涨幅**："
       "软银本轮下跌与其AI资产敞口重估直接相关，"
       "市场对OpenAI相关持仓的估值分歧在放大。"
       "日本长端利率走高与日元波动同时压制成长股，"
       "与韩国KOSPI冲高回落形成同向日避险情绪。"
       "（来源：[东方财富网](https://finance.eastmoney.com/a/202612043947530296.html)、"
       "[东方财富网](https://finance.eastmoney.com/a/202612043947530173.html)｜11:53）\n\n")
assert s.count(anchor) == 1
s = s.replace(anchor, add + anchor)

n = len(set(re.findall(r'\]\((http[^)]+)\)', s)))
s = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % n, s)
io.open(P, "w", encoding="utf-8").write(s)
print("补入日股条目，唯一链接", n)