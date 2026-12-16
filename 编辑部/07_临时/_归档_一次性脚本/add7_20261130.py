# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **人民币对美元中间价11月30日报6.7080"
add = """- **证监会11月30日披露，今年以来公募基金、券商自营、养老金、保险资金等机构投资者与中长期资金合计净买入A股近8500亿元，其中10月初以来逆势净买入约2800亿元。** 监管部门称相关资金在市场波动期间持续发挥稳定作用。（来源：[财联社](https://www.cls.cn/detail/2547887)｜时间：11月30日12时）

"""
assert anchor in s, "anchor missing"
assert "近8500亿元" not in s, "already added"
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))