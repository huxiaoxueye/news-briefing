# -*- coding: utf-8 -*-
"""把 11-24 晚报的「央视《新闻联播》·微信公众号」链接改引 tv.cctv.com 逐条原片。

为什么必须按内容定位而非全局替换：11 条共用同一个公众号 URL，
但各自对应联播的不同条目，须映射到不同的原片页。

映射依据：央视网《新闻联播》20261124 19:00 节目单 + 逐条原片页实测。
每条原片 URL 均已 WebFetch 验证可访问。
"""
import re
import sys

P = "05_归档/2026-11/新闻晚报_2026-11-24.md"

OLD = ("[央视《新闻联播》·微信公众号](http://mp.weixin.qq.com/s?__biz="
       "MzcwMDUxMDIwMA==&mid=2247484061&idx=1&sn=40f63e35df4d213be75075e"
       "70f4879f6&chksm=f55b0b77a71b877a5760119f78f1909c349fa47908071ee"
       "3e746316f6c8d44dca12bb30b6331#rd)")

# (识别关键词, 替换成的来源行内容)
MAP = [
    ("丁薛祥访新并主持中新双边合作机制会议，双方同意拓展人工智能",
     "[央视网《新闻联播》](https://tv.cctv.com/2026/11/24/"
     "VIDEPixTS6Q8OfuKqv2Oz2nI261124.shtml)"),
    ("习近平向\"声援巴勒斯坦人民国际日\"纪念大会致贺电",
     "[央视网《新闻联播》](https://tv.cctv.com/2026/11/24/"
     "VIDEb21PXT3mic7y5AErc3YS261124.shtml)"),
    ("丁薛祥访新并主持中新双边合作机制会议，新方期待深化人工智能",
     "[央视网《新闻联播》](https://tv.cctv.com/2026/11/24/"
     "VIDEPixTS6Q8OfuKqv2Oz2nI261124.shtml)"),
    ("\"技能照亮前程\"行动明确",
     "[央视网《新闻联播》](https://tv.cctv.com/2026/11/24/"
     "VIDEbWDpK2yBwXJNxLFhDhZE261124.shtml)"),
    ("冬修水利进入黄金期",
     "[央视网《新闻联播》](https://tv.cctv.com/2026/11/24/"
     "VIDEE6Dlurz37eSQ7CHxuV6b261124.shtml)"),
    ("全国总工会启动2027年元旦春节送温暖活动",
     "[央视网《新闻联播·国内联播快讯》](https://tv.cctv.com/2026/11/24/"
     "VIDE7hDeg1EONSxpzZM8vxTy261124.shtml)"),
    ("国开行2026年度国家助学贷款发放完成",
     "[央视网《新闻联播·国内联播快讯》](https://tv.cctv.com/2026/11/24/"
     "VIDE7hDeg1EONSxpzZM8vxTy261124.shtml)"),
    ("商务部明确\"十五五\"深化\"一带一路\"经贸合作三条主线",
     "[央视网《新闻联播》](https://tv.cctv.com/2026/11/24/"
     "VIDEummbmt0W9WpB5ozcJZ5h261124.shtml)"),
    ("第六批鼓励研发申报儿童药品清单发布",
     "[央视网《新闻联播·国内联播快讯》](https://tv.cctv.com/2026/11/24/"
     "VIDE7hDeg1EONSxpzZM8vxTy261124.shtml)"),
    ("欧洲能源价格再度走高",
     "[央视网《新闻联播》](https://tv.cctv.com/2026/11/24/"
     "VIDEFExLfHuOYOC0c7UvQ5GO261124.shtml)"),
    ("地缘三线同日推进",
     "[央视网《新闻联播》](https://tv.cctv.com/2026/11/24/"
     "VIDEQZxX6idKx2q8YfBf7NrF261124.shtml)／"
     "[央视网《新闻联播·国际联播快讯》](https://tv.cctv.com/2026/11/24/"
     "VIDEyaSIpSU2g1Cc2iufY5Nt261124.shtml)"),
]

txt = open(P, encoding="utf-8").read()
lines = txt.split("\n")

hit = 0
unmatched = []
for i, ln in enumerate(lines):
    if OLD not in ln:
        continue
    for kw, new in MAP:
        if kw in ln:
            lines[i] = ln.replace(OLD, new)
            hit += 1
            print("第 %d 行 → %s" % (i + 1, new[:56]))
            break
    else:
        unmatched.append((i + 1, ln[:70]))

out = "\n".join(lines)
open(P, "w", encoding="utf-8").write(out)

print()
print("替换 %d 处；剩余公众号链接 %d 处"
      % (hit, out.count("MzcwMDUxMDIwMA")))

if unmatched:
    print()
    print("!! 未匹配的含旧链接行：")
    for n, s in unmatched:
        print("   第 %d 行：%s" % (n, s))
    sys.exit(1)

if out.count("MzcwMDUxMDIwMA") != 0:
    print("!! 仍有未替换的公众号链接")
    sys.exit(1)

if hit != 11:
    print("!! 替换数应为 11，实际 %d" % hit)
    sys.exit(1)

print("✓ 11 处全部替换完成")
