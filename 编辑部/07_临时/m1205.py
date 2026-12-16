#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-05 早报篇幅量测：按 textmetric 口径逐条报字数与需砍量。"""
import sys, re, io, json
sys.path.insert(0, r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部")
from textmetric import plain_len, speed_chars, BODY_MAX, FOCUS_MAX

P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-05.md"
lines = io.open(P, encoding="utf-8").read().split("\n")

sec = ""
cur = None
items = []  # (lineno, sec, text)
for i, ln in enumerate(lines):
    if ln.startswith("## "):
        sec = ln[3:].strip()
        continue
    if ln.startswith("- **"):
        items.append((i, sec, ln[2:].strip()))
    elif re.match(r"^\d+\. \*\*", ln):
        items.append((i, sec, ln.strip()))

total_over = 0
report = []
for i, s, txt in items:
    cap = FOCUS_MAX if "特别关注" in s else BODY_MAX
    n = plain_len(txt)
    if "速览" in s:
        n2, verdict = speed_chars(txt)
        flag = "" if verdict == "ok" else verdict
        cap = 80 if verdict == "超硬上限" else 70
    else:
        flag = "OVER" if n > cap else ""
    if flag:
        over = n - int(cap * 0.95)
        total_over += max(0, over)
        report.append((i + 1, s[:6], n, cap, over, txt[:24]))
    print(f"{i+1:4d} {s[:6]:>6} {n:4d}/{cap}  {flag}")

print("\n超限条目：")
for r in report:
    print(f"  L{r[0]} {r[1]} {r[2]}字 每条需砍≈{r[4]}  {r[5]}")
print(f"\n合计需砍 ≈ {total_over} 字 / {len(report)} 条")