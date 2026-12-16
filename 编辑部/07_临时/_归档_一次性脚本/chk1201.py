# -*- coding: utf-8 -*-
import re
p = "05_归档/2026-12/新闻午报_2026-12-01.md"
s = open(p, encoding="utf-8").read()
mk = re.search(r"## 一、午报速览(.*?)\n---", s, re.S).group(1)
print("--- 速览字数 ---")
for m in re.finditer(r"^\d+\.\s+(.+)$", mk, re.M):
    it = m.group(1)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    n = len(re.sub(r"\s", "", plain))
    flag = "!!>80!!" if n > 80 else ("  <40 " if n < 40 else "  ok  ")
    print(f"{flag} {n:>3}  " + it.replace("**", "")[:34])
print()
links = re.findall(r"\]\((https?://[^)]+)\)", s)
print("总链接", len(links), "唯一", len(set(links)))
mm = re.search(r"（\d+条唯一链接均返回 200）", s)
print("文末声明:", mm.group(0) if mm else "未找到")
