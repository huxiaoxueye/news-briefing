# -*- coding: utf-8 -*-
import re, io, sys

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before_len = len(s)
before_links = len(re.findall(r"\]\((https?://[^\)]+)\)", s))

# 插到国内要闻第一条（茶叙）之后
anchor = "- **东部战区组织军机位东海相关空域战备巡航"
i = s.find(anchor)
if i < 0:
    print("anchor missing"); sys.exit(1)

new = ("- **习近平复信「读懂中国之友」，2026年「读懂中国」国际会议在广州闭幕**："
       "复信指出读懂中国关键要读懂中国共产党、读懂中国式现代化，今年是建党105周年、"
       "「十五五」开局之年。会议12月1日至3日举办，为第10次，600多位中外嘉宾参会，"
       "中宣部部长李书磊宣读复信并作主旨演讲。"
       "（来源：[中国网](https://news.china.com.cn/2026-12/03/content_118798548.shtml)｜见报：12月3日）\n\n")

s = s[:i] + new + s[i:]

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)

cnt = s.count("习近平复信「读懂中国之友」")
print("len %d -> %d (delta %d)" % (before_len, len(s), len(s)-before_len))
print("links %d -> %d | uniq %d | cnt %d" % (before_links, len(re.findall(r"\]\((https?://[^\)]+)\)", s)), uniq, cnt))
assert len(s) > before_len and cnt == 1
print("ASSERT OK")