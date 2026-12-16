import re, sys
p = r"05_归档/2026-12/新闻早报_2026-12-01.md"
s = open(p, encoding="utf-8").read()
body = s
lines = body.split("\n")
# 找出各节
secidx = {}
for i, ln in enumerate(lines):
    m = re.match(r"^##\s+([一二三四五六七八九十])、(.+)$", ln.strip())
    if m:
        secidx[i] = m.group(2).strip()
keys = sorted(secidx)
for k, i in enumerate(keys):
    sec = secidx[i]
    end = keys[k+1] if k+1 < len(keys) else len(lines)
    cap = 250 if sec == "特别关注" else 200
    for j in range(i+1, end):
        it = lines[j]
        mm = re.match(r"^\s*[-*]\s+(.+)$", it)
        if not mm:
            continue
        t = mm.group(1)
        plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", t)
        plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
        plain = re.sub(r"\*\*|__|[*`>]", "", plain)
        chars = len(re.sub(r"\s", "", plain))
        if chars > cap * 0.88:
            print(f"L{j+1} [{sec}] {chars}/{cap}  {t[:26]}")