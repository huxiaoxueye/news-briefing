# -*- coding: utf-8 -*-
import io, re, sys

P = "05_归档/2026-12/新闻午报_2026-12-05.md"
s = io.open(P, encoding="utf-8").read()
o = len(s)

URL = "https://www.ce.cn/xwzx/gnsz/gdxw/202612/t20261205_3320733.shtml"

anchor6 = "\n## 六、财经新闻\n\n- **现货黄金V型反转涨1.65%报3795美元"
new6 = ("\n## 六、财经新闻\n\n"
        "- **上一交易日A股放量下挫，沪指跌1.24%报3618.69点、三市成交20401亿元，今日休市**："
        "12月4日受外围市场集体下挫影响，上证指数收3618.69点跌1.24%，深证成指10701.06点跌3.03%，"
        "创业板指2354.09点跌4.48%，科创综指1526.32点跌2.75%。沪深北三市全天成交20401亿元、较前一交易日放量约4000亿元，"
        "AI硬件端再遭抛售，资金抱团银行、白酒、家电等防御板块。12月5日为周六，A股休市。"
        "（来源：[中国经济网](" + URL + ")｜12月5日见报）\n\n"
        "- **现货黄金V型反转涨1.65%报3795美元")
if anchor6 not in s:
    print("MISS sec6"); sys.exit(1)
s = s.replace(anchor6, new6, 1)

old8 = "（[东方财富](https://caifuhao.eastmoney.com/news/20261205071736315614100)｜12月4日收盘）"
new8 = "（[中国经济网](" + URL + ")｜12月5日见报）"
if old8 not in s:
    print("MISS speed8"); sys.exit(1)
s = s.replace(old8, new8, 1)

n = len(set(re.findall(r"\]\((http[^)]+)\)", s)))
s = re.sub(r"\d+条唯一链接", str(n) + "条唯一链接", s)

io.open(P, "w", encoding="utf-8").write(s)
print("ok orig=%d new=%d links=%d" % (o, len(s), n))