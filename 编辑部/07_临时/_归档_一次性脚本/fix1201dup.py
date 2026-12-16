# -*- coding: utf-8 -*-
p = r"05_归档/2026-12/新闻早报_2026-12-01.md"
lines = open(p, encoding="utf-8").read().split("\n")
assert lines[98].startswith("- **MSCI中国指数调整生效"), lines[98][:40]
assert lines[99].startswith("- **MSCI中国指数调整生效"), lines[99][:40]
del lines[98]
open(p, "w", encoding="utf-8").write("\n".join(lines))
print("ok")