# -*- coding: utf-8 -*-
import io, re
P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-04.md"
s = io.open(P, encoding="utf-8").read()

old = "但NAND现货两周内跌约20%，TrendForce把四季度NAND合约涨幅从15%—20%下调至8%—13%，预计2027年一季度转跌。"
new = "但NAND现货两周内跌约20%，TrendForce把四季度NAND合约涨幅从15%—20%下调至8%—13%，并料2027年一季度转跌。"
assert s.count(old) == 1
s = s.replace(old, new)

old2 = "价格已传导至终端：小米将2027年手机出货目标从1.2亿台下修至9000万台、降25%，联想降20%。DRAM与HBM紧缺延续至2027年，NAND涨价周期近尾声。"
new2 = "终端已受影响：小米将2027年手机出货目标从1.2亿台下修至9000万台、降25%，联想降20%。DRAM与HBM紧缺延续至2027年。"
assert s.count(old2) == 1
s = s.replace(old2, new2)

n = len(set(re.findall(r'\]\((http[^)]+)\)', s)))
s = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % n, s)
io.open(P, "w", encoding="utf-8").write(s)
print("ok", n)