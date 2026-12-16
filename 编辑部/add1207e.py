# -*- coding: utf-8 -*-
import io, sys

p = "05_归档/2026-12/新闻晚报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

anchor = "公司直接控股股东未变。"
idx = s.find(anchor)
assert idx > 0, "anchor not found"

new_item = (
    "\n\n- **香港证监会暂停汇舸环保股份交易，指其IPO涉嫌人为操纵**："
    "12月7日晚，香港证监会依据《证券及期货（在证券市场上市）规则》，"
    "自当日上午9时起暂停汇舸环保（02613.HK）股份交易，称调查期间暂停买卖"
    "对维持有序公平市场及维护投资大众利益属需要或合宜。证监会指其招股可能曾被人为操纵、"
    "以营造股份需求非真实的表象，招股章程等文件披露或在要项上虚假或具误导性，"
    "并怀疑部分募资以投资金融产品为名回流至主要承配人。该股2025年1月上市、"
    "发售价31.80港元，公开发售超购逾55倍而国际配售仅0.95倍。"
    "（来源：[东方财富](https://finance.eastmoney.com/a/202612073949127214.html)｜12月7日19:57）"
)

end = idx + len(anchor)
s = s[:end] + new_item + s[end:]
io.open(p, "w", encoding="utf-8").write(s)
print("inserted, len=", len(s))