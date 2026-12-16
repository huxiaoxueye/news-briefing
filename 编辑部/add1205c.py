# -*- coding: utf-8 -*-
import io, re, sys

P = "05_归档/2026-12/新闻午报_2026-12-05.md"
s = io.open(P, encoding="utf-8").read()
o = len(s)

anchor = "- **小鹏汇天与印尼鹰航签署战略合作备忘录，飞行汽车布局东南亚**"
add = ("- **国家级脑机接口数据中心筹建启动，临港实验室牵头建设**："
       "12月5日浦江创新论坛2026脑机接口大会开幕式上宣布启动筹建。该中心定位脑机数据核心基础设施，"
       "依托高性能算力底座、自主可控数据治理体系与行业级可信数据空间，汇聚多模态、全类型脑机接口临床与科研数据，"
       "提供数据全生命周期管理、隐私计算协同分析、脑机接口基座模型训练等一站式服务。"
       "（来源：[东方财富](https://finance.eastmoney.com/a/202612053948393785.html)｜12月5日12:03）\n\n")
if anchor not in s:
    print("MISS"); sys.exit(1)
s = s.replace(anchor, add + anchor, 1)

n = len(set(re.findall(r"\]\((http[^)]+)\)", s)))
s = re.sub(r"\d+条唯一链接", str(n) + "条唯一链接", s)

io.open(P, "w", encoding="utf-8").write(s)
print("ok orig=%d new=%d links=%d" % (o, len(s), n))