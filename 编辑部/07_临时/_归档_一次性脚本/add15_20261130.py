# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **港股11月30日午间收盘"
add = """- **11月30日上午主力资金净流入机器人概念83.83亿元、人形机器人63.58亿元、芯片概念50.06亿元，这三方向合计涨停超160家；光通信、CPO、5G概念净流出，其中光通信净流出超48亿元。** 个股端光迅科技净买入超5亿元居首，新易盛遭净卖出超15亿元居首。（来源：[同花顺](https://news.10jqka.com.cn/20261130/c682344245.shtml)／[财联社](https://www.cls.cn/detail/2547800)｜时间：11月30日11时45分）

"""
assert anchor in s, "anchor missing"
assert "83.83亿" not in s
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))