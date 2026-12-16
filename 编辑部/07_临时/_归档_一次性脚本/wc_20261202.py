import re, sys

LIMIT_NORMAL, LIMIT_FOCUS = 200, 250

path = sys.argv[1]
lines = open(path, encoding="utf-8").read().split("\n")
sec = ""
for i, ln in enumerate(lines, 1):
    if ln.startswith("## "):
        sec = ln[3:].strip()
        continue
    mm = re.match(r"^\s*[-*]\s+(.+)$", ln)
    if not mm:
        continue
    it = mm.group(1)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    chars = len(re.sub(r"\s", "", plain))
    cap = LIMIT_FOCUS if sec == "特别关注" else LIMIT_NORMAL
    flag = "OVER" if chars > cap else ("near" if chars > cap * 0.9 else "ok")
    print(f"{i}\t{chars}\t{flag}\t{sec}\t{it[:26]}")