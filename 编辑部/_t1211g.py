# -*- coding: utf-8 -*-
import io, sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部")
from textmetric import plain_len

P = r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部\05_归档\2026-12\新闻早报_2026-12-11.md"
s = io.open(P, encoding="utf-8").read()

anchor = "长江存储由14%回落至13%。（来源：[财联社·网易](https://www.163.com/dy/article/LDRF4MG305568W0A.html)｜12月11日）"
new = anchor + """

- **玛莎拉蒂与江淮、鸿蒙智行、引望签战略合作协议，在华纯电及增程车型拟用"尊界"品牌**：12月10日Stellantis集团在意大利摩德纳发布玛莎拉蒂新战略。分工为江淮输出电动汽车开发与制造能力、引望提供智能汽车零部件、鸿蒙智行提供软件与智能整车技术及零售能力，玛莎拉蒂主导设计与底盘调校。目标把豪华市场覆盖率由35%提升至75%，对品牌投资需求较原规划降50%、生产成本降20%；全新Levante SUV 2028年推出。（来源：[每日经济新闻](https://www.nbd.com.cn/articles/2026-12-10/4675185.html)｜12月10日）"""
if anchor in s:
    s = s.replace(anchor, new)
else:
    print("MISS anchor")
io.open(P, "w", encoding="utf-8").write(s)
for ln in new.split("\n"):
    if ln.startswith("- **玛莎拉蒂"):
        print(plain_len(ln))