# -*- coding: utf-8 -*-
import io, re, sys

p = '05_归档/2026-11/新闻早报_2026-11-30.md'
body = io.open(p, encoding='utf-8').read()


def count(it):
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))


# 按节切分，复刻机检口径
secs = re.split(r"^##\s+", body, flags=re.M)
for s in secs[1:]:
    name = s.split("\n", 1)[0].strip()
    cap = 250 if "特别关注" in name else 200
    if "速览" in name:
        continue
    for mm in re.finditer(r"^\s*[-*]\s+(.+)$", s, flags=re.M):
        it = mm.group(1)
        c = count(it)
        if c > 190:
            flag = "OVER" if c > cap else "near"
            print(f"{flag:4} {c:3}  [{name}] {it[:34]}")