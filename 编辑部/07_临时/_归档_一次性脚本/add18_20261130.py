# -*- coding: utf-8 -*-
import io

p = r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部\05_归档\2026-11\新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **央行11月30日开展10835亿元隔夜逆回购"
item = (
    "- **创新药概念11月30日盘中拉升，通化金马1分钟直线涨停走出6天3板，阿拉丁涨超15%，"
    "太龙药业、石药创新、昭衍新药、塞力医疗涨超5%。** 触发点为腾讯生命科学实验室主导的"
    "AI药物研究登上《Nature》主刊：其ORIDTP平台从头设计双靶点治疗性多肽，先导分子在"
    "肥胖小鼠中于现有药物十分之一摩尔剂量下减重与摄食抑制效果优于司美格鲁肽。"
    "（来源：[证券时报·网易](https://www.163.com/dy/article/LCVQKV1K053469RG.html)｜时间：11月30日10时59分）\n"
)

assert anchor in s, "anchor missing"
assert "创新药概念11月30日" not in s, "already added"

s = s.replace(anchor, item + anchor, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("OK 已补入创新药条目")