# -*- coding: utf-8 -*-
import io, re
P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-04.md"
s = io.open(P, encoding="utf-8").read()

def R(o, n, c=1):
    global s
    k = s.count(o)
    print(("OK " if k == c else "MISS ") + str(k), o[:34])
    if k == c:
        s = s.replace(o, n)

# 存储特别关注 253 -> 244 左右
R("DRAM现货价连续10个月刷新历史新高、DDR5 16GB单颗报52美元；但NAND现货价两周内跌约20%，TrendForce把四季度NAND合约涨幅从15%—20%下调至8%—13%，并预计2027年一季度转跌。",
  "DRAM现货价连续10个月刷新历史新高、DDR5 16GB单颗报52美元；但NAND现货两周内跌约20%，TrendForce把四季度NAND合约涨幅从15%—20%下调至8%—13%，预计2027年一季度转跌。")

# 链接数按实际回写
n = len(set(re.findall(r'\]\((http[^)]+)\)', s)))
s = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % n, s)

io.open(P, "w", encoding="utf-8").write(s)
print("唯一链接", n)