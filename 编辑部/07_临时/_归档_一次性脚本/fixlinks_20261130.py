# -*- coding: utf-8 -*-
import io, re

p = r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部\05_归档\2026-11\新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

u = len(set(re.findall(r"\]\((http[^)]+)\)", s)))
before = re.findall(r"\d+条唯一链接", s)
s = re.sub(r"\d+条唯一链接", "%d条唯一链接" % u, s)
io.open(p, "w", encoding="utf-8").write(s)
print("回写前:", before, "-> 回写后:", u)