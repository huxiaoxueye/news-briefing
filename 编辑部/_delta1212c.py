# -*- coding: utf-8 -*-
"""等待期差集 v3：2-gram 覆盖率，容忍改写"""
import re, io

EM = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/_em1212w8.txt"
MD = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-12.md"

md = io.open(MD, encoding="utf-8").read()
plain = re.sub(r"https?://\S+", "", md)
plain = re.sub(r"[^一-龥A-Za-z0-9]", "", plain)
grams = set(plain[i:i+2] for i in range(len(plain) - 1))

txt = io.open(EM, encoding="utf-8").read()
blocks = re.split(r"\n(?=\s*\d+\.\s)", txt)

rows = []
for b in blocks:
    m = re.search(r"【(\d{2}-\d{2})\s+(\d{2}):(\d{2})】", b)
    if not m:
        continue
    d, hh, mm = m.group(1), int(m.group(2)), int(m.group(3))
    if d != "12-12" or hh < 5 or (hh == 5 and mm < 30):
        continue
    link = re.search(r"(https?://\S+)", b)
    title = b.split("　【")[0]
    title = re.sub(r"^\s*\d+\.\s*", "", title).strip()
    if "融资净" in title or "融资余额" in title or "拟出售" in title or "获授" in title or "行权并减持" in title:
        continue
    if not link:
        continue
    t = re.sub(r"[^一-龥A-Za-z0-9]", "", title)
    if len(t) < 4:
        continue
    g = set(t[i:i+2] for i in range(len(t) - 1))
    ratio = len(g & grams) / len(g)
    rows.append((ratio, f"{d} {hh:02d}:{mm:02d}", title, link.group(1).strip()))

rows.sort(key=lambda r: r[0])
n = 0
for ratio, t, ti, u in rows:
    if ratio < 0.55:
        n += 1
        print("%.2f %s | %s\n    %s" % (ratio, t, ti, u))
print("\n疑似未进稿 %d 条 / 窗口内样本 %d 条" % (n, len(rows)))
