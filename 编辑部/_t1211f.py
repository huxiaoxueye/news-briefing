# -*- coding: utf-8 -*-
import io, sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部")
from textmetric import plain_len

P = r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部\05_归档\2026-12\新闻早报_2026-12-11.md"
lines = io.open(P, encoding="utf-8").read().split("\n")
NEW = [
 "- **芯片元器件迎来新一轮涨价：PI、Altera、Semtech相继发函，10月以来已十余家**：Power Integrations通知客户自2027年一季度对部分产品线提价；FPGA厂商Altera自2027年1月17日起调价；Semtech已于2026年12月1日率先落地。三家公司均提及能源、原材料及元器件成本上升，Semtech另称所有产品线供应仍然受限。（来源：[上海证券报·腾讯新闻](https://news.qq.com/rain/a/20261211A04S2E00)｜12月11日）",
]
for item in NEW:
    print(plain_len(item))
for i, ln in enumerate(lines):
    if ln.startswith("- **芯片元器件迎来新一轮涨价"):
        lines[i] = NEW[0]
        break
io.open(P, "w", encoding="utf-8").write("\n".join(lines))
print("ok")