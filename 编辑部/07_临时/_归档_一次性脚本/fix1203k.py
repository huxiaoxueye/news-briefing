# -*- coding: utf-8 -*-
import re, io, sys
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before = len(s)

# 1) 互联网收入条换源
old = "（来源：[中国证券网](https://www.cnstock.com/commonDetail/837724)｜发布：12月2日）"
new = "（来源：[中宏网](https://www.zhonghongwang.com/show-257-482302-1.html)｜发布：12月3日）"
assert old in s, "old 837724"
s = s.replace(old, new)

# 2) 在互联网收入条之后补软件业数据（必采④类）
anchor = "- **发改委、央行等18部门同步废止五份守信联合激励备忘录"
i = s.find(anchor)
assert i > 0
sw = ("- **前10月软件业务收入132352亿元同比增长8.1%，利润总额仅增0.9%**："
      "软件业务出口585.2亿美元、同比增长12.4%。信息技术服务收入同比增长9%、占全行业69.4%，"
      "其中集成电路设计收入增长22.4%、云计算大数据服务增长10.2%；软件产品收入增长4.8%。"
      "东部地区占全国83.2%，北京、广东、江苏、上海、山东居前五。"
      "（来源：[人民邮电报](https://rmydb.cnii.com.cn/html/2026/20261203/20261203_001/20261203_001_02_5269.html)｜发布：12月3日）\n\n")
s = s[:i] + sw + s[i:]

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)
print("len", before, "->", len(s), "| uniq", uniq)
print("cnt sw", s.count("前10月软件业务收入132352亿元"))
print("cnstock left", s.count("cnstock.com"))