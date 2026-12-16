# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

assert "三星电子已向董事会展示" not in s

anchor = "- **【未证实】OPEC+本轮产量框架的产能评估"
add = """- **【未证实】据媒体11月30日转述知情人士消息，三星电子已向董事会展示首款人形机器人原型，计划2027年1月在美国拉斯维加斯消费电子展首次公开。** 三星未作官方确认，量产时间表亦未公布。该消息当日带动A股人形机器人板块涨6.10%、物理AI概念走强，绿的谐波涨超13%，宁波东力6天5板、光洋股份6天4板。**请勿据此决策**。（来源：[智通财经](https://www.zhitongcaijing.com/content/detail/1530666.html)｜时间：11月30日12时）

"""
assert anchor in s, "anchor missing"
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))