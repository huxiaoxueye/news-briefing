# -*- coding: utf-8 -*-
"""按 trim.py 纪律批量压缩：首句导语永不删，从末句起整句删。"""
import re, sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
lines = s.split("\n")

CAP_N, CAP_F = 200, 250
out = []
cur_sec = ""
changed = []

def plain_len(it):
    t = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    t = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\*\*|__|[*`>]", "", t)
    return len(re.sub(r"\s", "", t))

for ln in lines:
    m = re.match(r"^##\s*[一二三四五六七八九十]+、(.+)$", ln)
    if m:
        cur_sec = m.group(1).strip()
        out.append(ln); continue
    mm = re.match(r"^(\s*[-*]\s+)(.+)$", ln)
    if not mm or cur_sec in ("晚报速览",):
        out.append(ln); continue

    cap = CAP_F if cur_sec == "特别关注" else CAP_N
    if plain_len(mm.group(2)) <= cap:
        out.append(ln); continue

    body = mm.group(2)
    sm = re.search(r"（来源[：:].*$", body)
    src = ""
    if sm:
        src = sm.group(0)
        body = body[:sm.start()]
    # 拆句：保留句末标点
    parts = re.findall(r"[^。]*。|[^。]+$", body)
    parts = [x for x in parts if x.strip()]
    while len(parts) > 1 and plain_len("".join(parts) + src) > cap:
        parts.pop()
    newbody = "".join(parts).rstrip()
    if not newbody.endswith(("。", "；", "）", "”")):
        newbody = newbody.rstrip("，、；") + "。"
    newline = mm.group(1) + newbody + src
    changed.append((plain_len(mm.group(2)), plain_len(newbody + src), newbody[:24]))
    out.append(newline)

open(p, "w", encoding="utf-8").write("\n".join(out))
print("压缩 %d 条：" % len(changed))
for a, b, h in changed:
    print("  %3d -> %3d  %s" % (a, b, h))