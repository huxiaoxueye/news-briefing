# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **三星电子将多款关键存储芯片合约价"
add = """- **据北极星储能网统计，2026年1—10月共20家企业发布储能系统及电芯集采招标合计153GWh、同比增106%，其中133GWh已完成中标落地；系统集采均价回升至0.5元/Wh以上、同比升12%。** 央企以117GWh占76.4%，中国能建38.2GWh为最大需求方，中国电气装备20.8GWh、国家电投19GWh，三家合计占50.9%。2025年系统报价曾跌至0.37元/Wh。（来源：[新浪网](https://k.sina.com.cn/article_1941655485_73bb4fbd00101f5qp.html)｜时间：11月30日）

"""
assert anchor in s, "anchor missing"
assert "153GWh" not in s
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))