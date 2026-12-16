# -*- coding: utf-8 -*-
import io, re
P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/07_临时/日复盘卡_2026-12.md"
s = io.open(P, encoding="utf-8").read()

row = ("| 2026-12-09 午报 | 待签发（准点 12:30） | 1/1 | 0／0（待 finish 后回填：机检 A0、唯一链接 47 条全 200、6 条巨潮 PDF 已逐份核金额股数） |\n")

marker = "| **累计（12月）** |"
i = s.find(marker)
assert i > 0
s = s[:i] + row + s[i:]
io.open(P, "w", encoding="utf-8").write(s)
print("指标行已插入")