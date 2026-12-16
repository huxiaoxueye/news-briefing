# -*- coding: utf-8 -*-
import io

p = r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部\07_临时\日复盘卡_2026-11.md"
s = io.open(p, encoding="utf-8").read()

old = "| 2026-11-30 午报 | 1/1（12:13 落盘定稿，早于 12:28 硬线 15 分钟；12:30 准点推送） | 1/1 | 0／0（机检 A0/B0；C 级若干篇幅接近上限） |"
new = "| 2026-11-30 午报 | 1/1（12:13 落盘定稿，早于 12:28 硬线 15 分钟；12:25 补入创新药一条后复检重渲，12:30 准点推送） | 1/1 | 0／0（机检 A0/B0；57 条唯一链接全 200；C 级若干篇幅接近上限） |"

assert old in s, "row missing"
assert "12:25 补入创新药" not in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("OK 复盘卡已更新")