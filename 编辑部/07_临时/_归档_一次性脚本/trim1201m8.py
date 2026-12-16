# -*- coding: utf-8 -*-
import re

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-01.md"
s = open(p, encoding="utf-8").read()
lines = s.split("\n")

FIX = [
# 聚苯硫醚：删税率枚举中的冗项，保留四国核心
("**对日美韩马进口聚苯硫醚续征反倾销税5年**",
 "**对日美韩马进口聚苯硫醚续征反倾销税5年**：商务部公告2026年第62号公布期终复审裁定，认定若终止措施，倾销及对国内产业的损害可能继续或再度发生，征税范围对应税则号39119000。税率分国别分企业：日本东丽26.9%、其他日本公司69.1%；美国世索科214.1%、其他220.9%；韩国东丽尖端素材26.4%、其他46.8%；马来西亚大赛璐23.3%、其他40.5%。"),
# SpaceX：精炼
("**〔未证实〕**",
 "**〔未证实〕** 市场传闻SpaceX与特斯拉正商讨全股票合并，或于年底前达成、有望成为史上规模最大企业合并，谈判重点为换股比例。报道提示谈判仍可能持续更久。两者合计市值约3.4万亿美元（SpaceX约1.8万亿、特斯拉略低于1.6万亿），溢价需约20%或更高方能争取特斯拉过半数股东赞成。未见公告确认。"),
]

for head_anchor, newline in FIX:
    done = False
    for i, ln in enumerate(lines):
        if ln.startswith(head_anchor):
            idx = ln.find("（来源")
            tail = ln[idx:] if idx >= 0 else ""
            lines[i] = newline + tail
            done = True
            break
    print(("OK  " if done else "MISS") , head_anchor[:20])

# 阶跃：再压 4 字
for i, ln in enumerate(lines):
    if ln.startswith("**阶跃星辰认领匿名模型HungerG"):
        ln = ln.replace("该模型未公开参数即登陆OpenCode、Qoder两大编程平台", "该模型未公开参数即登陆OpenCode、Qoder两平台")
        ln = ln.replace("7天匿名盲测期间OpenCode周总调用量进入前三", "7天匿名盲测期间周总调用量进入前三")
        lines[i] = ln
        break

open(p, "w", encoding="utf-8").write("\n".join(lines))
print("done")