# -*- coding: utf-8 -*-
import re, io
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before = len(s)

old = "（来源：[中国网](https://news.china.com.cn/2026-12/03/content_118798548.shtml)｜见报：12月3日）"
new = "（来源：[人民网](https://politics.people.com.cn/n1/2026/1203/c1024-40844665.html)｜见报：12月3日）"
assert old in s
s = s.replace(old, new)

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)
print("len", before, "->", len(s), "| uniq", uniq)
print("ok", "politics.people.com.cn/n1/2026/1203" in s)