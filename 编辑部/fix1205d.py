# -*- coding: utf-8 -*-
import io, sys
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-05.md"
s = io.open(p, encoding="utf-8").read()
old_anchor = "**豪威集团拟84.29亿元现金收购镭芯光电"
newline = '- **豪威集团拟84.29亿元现金收购镭芯光电99.1671%股份，董事会已通过**：12月4日公司与BEM等49名股东签约，以10.17元/股受让828,813,450股，对价842,903.2787万元，在董事会权限内无需股东会审议。标的为激光器芯片及光源模组IDM厂商，主产CW-DFB激光器，可满足800G、1.6T光模块光源需求。东洲评估收益法给出股东权益89.52亿元，增值率871.25%。（来源：[上海证券报](https://paper.cnstock.com/html/2026-12/05/content_2298392.htm)｜12月5日见报）'
old_anchor2 = "**美股三大指数集体收跌"
newline2 = '- **美股三大指数集体收跌，纳指跌2.37%、费城半导体指数跌6.4%**：美东12月4日，道指跌0.77%报50760.79点，标普500跌1.47%报7297.07点，纳指跌2.37%报24186.78点。英伟达跌近8%、ARM跌超10%、AMD跌超8%，甲骨文5年期CDS触及创纪录385个基点。中概股金龙指数跌1.08%。（来源：[每日经济新闻·腾讯新闻](https://news.qq.com/rain/a/20261205A05UQA00)｜12月5日）'

lines = s.split("\n")
done = 0
for i, ln in enumerate(lines):
    if ln.startswith("- ") and old_anchor in ln:
        lines[i] = newline; done += 1
    elif ln.startswith("- ") and old_anchor2 in ln:
        lines[i] = newline2; done += 1
if done != 2:
    print("MISS, done=", done); sys.exit(1)
io.open(p, "w", encoding="utf-8").write("\n".join(lines))
print("done")