# -*- coding: utf-8 -*-
"""等待期差集 v2：按标题关键词与成稿正文比对，避免 URL 判重的假阳性"""
import re, io

EM = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/_em1212w8.txt"
MD = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-12.md"

md = io.open(MD, encoding="utf-8").read()
# 正文去链接、去标点，供关键词命中
plain = re.sub(r"https?://\S+", "", md)
plain = re.sub(r"[\s，。；、：（）()《》“”\"'|｜·\-—]", "", plain)

txt = io.open(EM, encoding="utf-8").read()
blocks = re.split(r"\n(?=\s*\d+\.\s)", txt)

def key_tokens(t):
    # 取标题中 2 字以上的连续中文/数字/英文片段作为命中探针
    return [s for s in re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]{2,}", t) if len(s) >= 2]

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
    if "融资净" in title or "融资余额" in title:
        continue
    if not link:
        continue
    toks = key_tokens(title)
    if not toks:
        continue
    hit = sum(1 for t in toks if t in plain)
    ratio = hit / len(toks)
    rows.append((ratio, f"{d} {hh:02d}:{mm:02d}", title, link.group(1).strip(), hit, len(toks)))

rows.sort(key=lambda r: r[0])
print("候选（覆盖率<0.6 视为疑似未进稿）：")
n = 0
for ratio, t, ti, u, hit, tot in rows:
    if ratio < 0.6:
        n += 1
        print("%.2f %s | %s  [%d/%d]\n    %s" % (ratio, t, ti, hit, tot, u))
print("\n合计疑似未进稿 %d 条 / 全部窗口内 %d 条" % (n, len(rows)))
