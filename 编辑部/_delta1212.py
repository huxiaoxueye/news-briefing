# -*- coding: utf-8 -*-
"""等待期差集：_em1212w8.txt 中 12-12 05:30 之后、且未在成稿出现的快讯标题"""
import re, io, sys

EM = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/_em1212w8.txt"
MD = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-12.md"

md = io.open(MD, encoding="utf-8").read()
inmd = set(re.findall(r"https?://[^\s\)\|]+", md))

txt = io.open(EM, encoding="utf-8").read()
# 形如 "  12. 标题　【12-12 07:47】" + 下一行摘要 + 下一行链接
blocks = re.split(r"\n(?=\s*\d+\.\s)", txt)
out = []
for b in blocks:
    m = re.search(r"【(\d{2}-\d{2})\s+(\d{2}):(\d{2})】", b)
    if not m:
        continue
    d, hh, mm = m.group(1), int(m.group(2)), int(m.group(3))
    if d != "12-12":
        continue
    if hh < 5 or (hh == 5 and mm < 30):
        continue
    link = re.search(r"(https?://\S+)", b)
    if not link:
        continue
    u = link.group(1).strip()
    if u in inmd:
        continue
    title = b.split("】")[0]
    title = re.sub(r"^\s*\d+\.\s*", "", title).strip()
    title = title.split("　【")[0].strip()
    # 过滤融资融券批量
    if "融资净" in title or "融资余额" in title:
        continue
    out.append((f"{d} {hh:02d}:{mm:02d}", title, u))

print("未进稿候选（已滤融资融券批量）：%d 条" % len(out))
for t, ti, u in out:
    print("%s | %s\n    %s" % (t, ti, u))
