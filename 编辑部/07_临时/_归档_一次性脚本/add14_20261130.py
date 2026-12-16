# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **Adobe Analytics数据显示，美国黑色星期五线上支出"
add = """- **CME"美联储观察"11月30日数据显示，市场预期美联储12月加息25个基点的概率为98.9%、维持不变仅1.1%；到明年1月累计加息50个基点的概率为65.9%。** 加息路径成为人民币汇率与外资流向的主要外部变量，当日中间价报6.7080、贬值5个基点。（来源：[腾讯新闻·证券之星](https://news.qq.com/rain/a/20261130A08B3100)｜时间：11月30日12时）

"""
assert anchor in s, "anchor missing"
assert "98.9%" not in s
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))