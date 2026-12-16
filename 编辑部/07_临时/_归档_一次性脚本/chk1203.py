# -*- coding: utf-8 -*-
import io, re
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()

# 速览段
m = re.search(r"## 一、午报速览(.*?)## 二、", s, re.S)
seg = m.group(1)
items = re.findall(r"^\d+\.\s*(.+)$", seg, re.M)
print("速览条数:", len(items))
for n, it in enumerate(items, 1):
    body = re.sub(r"（\[.*?\]\(https?://[^\)]+\)｜[^）]*）", "", it).strip()
    txt = re.sub(r"[*#]", "", body)
    print("  %d. %d字" % (n, len(txt)), txt[:34])
    if len(txt) > 80 or len(txt) < 40:
        print("     ⚠ 超出 40—70 区间")

# 正文条目标题
titles = re.findall(r"^- \*\*(.+?)\*\*：", s, re.M)
print("\n正文条目数:", len(titles))
# 速览关键词 -> 正文命中粗查
keys = [
 ("沪指", "3667.94"), ("逆回购", "4510亿"), ("PMI", "51.4"),
 ("江南化工", "北化股份"), ("伦理", "强制性国标"), ("巴菲特", "96岁"),
 ("霍尔木兹", "87.44"), ("电子布", "7628"),
]
print("\n速览↔正文对应粗查：")
for k in keys:
    a = any(k[0] in t for t in titles)
    b = any(k[1] in t for t in titles)
    print("  %-10s 标题含'%s':%s 含'%s':%s" % (k[0], k[0], a, k[1], b))