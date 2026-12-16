# -*- coding: utf-8 -*-
"""按 selfcheck.py 8k 段口径统计每条正文字数"""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

path = sys.argv[1] if len(sys.argv) > 1 else r"05_归档/2026-12/新闻早报_2026-12-04.md"
body = open(path, encoding='utf-8').read()

LIMIT_NORMAL, LIMIT_FOCUS = 200, 250
cur = None
for ln, line in enumerate(body.split('\n'), 1):
    m = re.match(r"^##\s*[一二三四五六七八九十]+、(.+)$", line)
    if m:
        cur = m.group(1).strip()
        continue
    mm = re.match(r"^\s*[-*]\s+(.+)$", line)
    if not mm or cur is None:
        continue
    it = mm.group(1)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    chars = len(re.sub(r"\s", "", plain))
    cap = LIMIT_FOCUS if cur == "特别关注" else LIMIT_NORMAL
    flag = "OVER" if chars > cap else ("near" if chars > cap * 0.9 else "ok")
    head = re.sub(r"\*\*|[*`]", "", it)[:24]
    print(f"{ln}\t{chars}\t{cap}\t{flag}\t{cur}\t{head}")