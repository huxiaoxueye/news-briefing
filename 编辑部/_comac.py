# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻午报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **全球单机容量最大500兆瓦冲击式水轮机转轮"
i = s.index(anchor)
add = ("- **中国商飞在航展签署一批C919、C909订单，累计超250架**：国航、川航各签20架C919高原型，东海集团签20架C919，华夏航空签30架C909确认意向书；"
       "浦银金租签100架C919买卖协议，中银金租签60架（50架C919、10架C909）。（来源：[人民财讯·东方财富](https://finance.eastmoney.com/a/202612073948793872.html)｜12月7日12:20）\n\n")
s = s[:i] + add + s[i:]
io.open(p, "w", encoding="utf-8").write(s)
print("ok")