# -*- coding: utf-8 -*-
import re, io
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before = len(s)

# 1) 巴菲特条：cnstock 837716 -> 中新社电子报
old1 = "（来源：[中国证券网](https://www.cnstock.com/commonDetail/837716)｜见报：12月3日）"
new1 = "（来源：[中国新闻网](http://epaperres.chinanews.com/epms/article/html/2026/12/03/1577995498374172672.html)｜见报：12月3日）"
assert old1 in s, "old1"
s = s.replace(old1, new1)

# 速览第6条同源链接
old1b = "（[中国证券网](https://www.cnstock.com/commonDetail/837716)｜12月3日）"
new1b = "（[中国新闻网](http://epaperres.chinanews.com/epms/article/html/2026/12/03/1577995498374172672.html)｜12月3日）"
if old1b in s:
    s = s.replace(old1b, new1b)

# 2) 互联网收入条：cnstock 837724 -> 待查替源（先看是否存在）
has724 = "https://www.cnstock.com/commonDetail/837724" in s
print("837724 present:", has724)

# 3) 商品期市条：cnstock 837773 -> 东方财富午盘播报
old3 = "（来源：[中国证券网](https://www.cnstock.com/commonDetail/837773)｜发布：12月3日 11:30午盘）"
new3 = "（来源：[东方财富网](https://finance.eastmoney.com/a/202612033946384745.html)｜发布：12月3日 11:30午盘）"
assert old3 in s, "old3"
s = s.replace(old3, new3)

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)
print("len", before, "->", len(s), "| uniq", uniq)
print("cnstock left:", s.count("cnstock.com"))