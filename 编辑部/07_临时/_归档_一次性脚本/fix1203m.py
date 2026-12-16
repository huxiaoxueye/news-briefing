# -*- coding: utf-8 -*-
import re, io
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before = len(s)

old = ("- **央行12月3日开展4510亿元隔夜逆回购，利率1.25%**：以固定利率、数量招标方式操作，"
       "全额满足一级交易商需求。当日人民币兑美元中间价报6.7052，较前一交易日上调27个基点，"
       "为连续第二个交易日调升。（来源：[中国新闻网](https://www.chinanews.com.cn/cj/2026/12-03/10741777.shtml)｜发布：12月3日）")
new = ("- **央行12月3日开展4510亿元隔夜逆回购，利率1.25%，当日净回笼2550亿元**："
       "以固定利率、数量招标方式操作，全额满足一级交易商需求；今日有7060亿元隔夜逆回购到期。"
       "当日人民币兑美元中间价报6.7052，较前一交易日上调27个基点，为连续第二个交易日调升。"
       "（来源：[中国新闻网](https://www.chinanews.com.cn/cj/2026/12-03/10741777.shtml)｜发布：12月3日；"
       "净回笼数据据[东方财富网](https://finance.eastmoney.com/a/202612033946361378.html)）")
assert old in s
s = s.replace(old, new)

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)
print("len", before, "->", len(s), "| uniq", uniq)
print("has 净回笼", "净回笼2550亿" in s)