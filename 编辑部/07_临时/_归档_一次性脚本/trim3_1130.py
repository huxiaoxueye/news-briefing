# -*- coding: utf-8 -*-
"""细粒度压缩：从末尾按"逗号/分号/句号"切分的片段逐个删，够用即停。
保留首句前若干片段，绝不删导语主干。"""
import re, sys

p = sys.argv[1]
lines = open(p, encoding="utf-8").read().split("\n")
CAP_N, CAP_F = 200, 250
out, changed = [], []
cur_sec = ""


def plen(it):
    t = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    t = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\*\*|__|[*`>]", "", t)
    return len(re.sub(r"\s", "", t))


for ln in lines:
    m = re.match(r"^##\s*[一二三四五六七八九十]+、(.+)$", ln)
    if m:
        cur_sec = m.group(1).strip(); out.append(ln); continue
    mm = re.match(r"^(\s*[-*]\s+)(.+)$", ln)
    if not mm or cur_sec == "晚报速览":
        out.append(ln); continue

    cap = CAP_F if cur_sec == "特别关注" else CAP_N
    body = mm.group(2)
    if plen(body) <= cap:
        out.append(ln); continue

    sm = re.search(r"（来源[：:].*$", body)
    src, core = "", body
    if sm:
        src, core = sm.group(0), body[:sm.start()]

    frags = [x for x in re.split(r"(?<=[，。；、])", core) if x]
    # 保护底线：至少保留前 4 个片段（标题句主干）
    guard = max(4, int(len(frags) * 0.45))
    while len(frags) > guard and plen("".join(frags) + src) > cap:
        frags.pop()
    core_new = "".join(frags).rstrip("，、； ")
    if not core_new.endswith(("。", "）", "”")):
        core_new += "。"
    if core_new.endswith("；"):
        core_new = core_new[:-1] + "。"
    changed.append((plen(body), plen(core_new + src), core_new[-18:]))
    out.append(mm.group(1) + core_new + src)

open(p, "w", encoding="utf-8").write("\n".join(out))
print("压缩 %d 条：" % len(changed))
for a, b, t in changed:
    print("  %3d -> %3d  尾部:…%s" % (a, b, t))