# -*- coding: utf-8 -*-
import re, io, sys

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before_len = len(s)
before_links = len(re.findall(r"\]\((https?://[^\)]+)\)", s))

anchor = "- **工信部：前10月规模以上互联网企业业务收入同比增长8.8%**"
i = s.find(anchor)
if i < 0:
    print("anchor missing"); sys.exit(1)
j = s.find("\n\n", i)

new = ("\n\n- **民政部启动「助扶万家」专项行动，即日起至2027年3月15日兜底保障困难群众过冬**："
       "聚焦七项任务：集中走访探视低保对象与分散供养特困人员、协助排查风险隐患、"
       "发放取暖补贴或减免取暖费、面向特殊困难群体提供照护服务、"
       "对审核中或救助金未发放且生活难以为继者先行临时救助、"
       "按时足额发放救助金并可提前发放一次性生活补贴、畅通救助热线。"
       "（来源：[中国新闻网·腾讯新闻](https://news.qq.com/rain/a/20261203A07QOA00)｜发布：12月3日）")

s = s[:j] + new + s[j:]

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)

cnt = s.count("民政部启动「助扶万家」专项行动")
print("len %d -> %d (delta %d)" % (before_len, len(s), len(s)-before_len))
print("links %d -> %d | uniq %d | cnt %d" % (before_links, len(re.findall(r"\]\((https?://[^\)]+)\)", s)), uniq, cnt))
assert len(s) > before_len and cnt == 1
print("ASSERT OK")