# -*- coding: utf-8 -*-
p = "05_归档/2026-12/新闻早报_2026-12-13.md"
lines = open(p, encoding="utf-8").read().split("\n")
out = []
drops = ("- **中国海油集团完成本轮增持",
         "- **思林杰拟收购威湃创新九成股权",
         "- **山东药玻控制权变更为国药国际",
         "- **隆基绿能下调")
for ln in lines:
    if ln.startswith(drops):
        continue
    out.append(ln)
open(p, "w", encoding="utf-8").write("\n".join(out))
print("remaining items:", sum(1 for l in out if l.startswith("- **")))
