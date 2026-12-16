# -*- coding: utf-8 -*-
"""按 trim.py 纪律压缩：首句导语永不删；以分号为最小删除单元，从尾部整句/整子句删。"""
import re, sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
lines = s.split("\n")
CAP_N, CAP_F = 200, 250
out, changed = [], []
cur_sec = ""


def plain_len(it):
    t = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    t = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\*\*|__|[*`>]", "", t)
    return len(re.sub(r"\s", "", t))


def split_units(b):
    """以 。 和 ； 为界切分，标点随前段。"""
    return [x for x in re.findall(r"[^。；]*[。；]|[^。；]+$", b) if x.strip()]


for ln in lines:
    m = re.match(r"^##\s*[一二三四五六七八九十]+、(.+)$", ln)
    if m:
        cur_sec = m.group(1).strip()
        out.append(ln)
        continue
    mm = re.match(r"^(\s*[-*]\s+)(.+)$", ln)
    if not mm or cur_sec == "晚报速览":
        out.append(ln)
        continue

    cap = CAP_F if cur_sec == "特别关注" else CAP_N
    body = mm.group(2)
    if plain_len(body) <= cap:
        out.append(ln)
        continue

    sm = re.search(r"（来源[：:].*$", body)
    src, core = "", body
    if sm:
        src = sm.group(0)
        core = body[:sm.start()]

    units = split_units(core)
    # 首句（到第一个 。为止）永久保留
    keep, rest = [], []
    first_done = False
    for u in units:
        if not first_done:
            keep.append(u)
            if u.rstrip().endswith("。"):
                first_done = True
        else:
            rest.append(u)
    while rest and plain_len("".join(keep + rest) + src) > cap:
        rest.pop()

    body_new = "".join(keep + rest).rstrip("；，、 ")
    if not body_new.endswith(("。", "）", "”", "；")):
        body_new += "。"
    if body_new.endswith("；"):
        body_new = body_new[:-1] + "。"
    newline = mm.group(1) + body_new + src
    changed.append((plain_len(body), plain_len(body_new + src), body_new[:26]))
    out.append(newline)

open(p, "w", encoding="utf-8").write("\n".join(out))
print("压缩 %d 条：" % len(changed))
for a, b, h in changed:
    print("  %3d -> %3d  %s" % (a, b, h))