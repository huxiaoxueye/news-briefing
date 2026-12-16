# -*- coding: utf-8 -*-
import re, sys
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-01.md"
s = open(p, encoding="utf-8").read()
lines = s.split("\n")
cur = ""
cap = 200
for ln in lines:
    m = re.match(r"^##\s*[一二三四五六七八九十]+、(.+)$", ln.strip())
    if m:
        cur = m.group(1).strip()
        cap = 250 if cur == "特别关注" else 200
        continue
    m = re.match(r"^\s*[-*]\s+(.+)$", ln)
    if not m or cur in ("午报速览", ""):
        continue
    it = m.group(1)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    chars = len(re.sub(r"\s", "", plain))
    flag = "!!B!!" if chars > cap else ("  ~C~" if chars > cap*0.9 else "   ok")
    print(f"{flag} {chars:>4}/{cap}  [{cur}] {re.sub(r'[*]','',it)[:26]}")