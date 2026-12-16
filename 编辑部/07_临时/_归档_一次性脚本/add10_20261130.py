# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **据Choice测算，9月28日至11月27日股票型ETF净流入"
add = """- **港股11月30日午间收盘，恒生指数涨0.78%报22870.74点、恒生科技指数涨0.76%、国企指数涨0.71%，存储概念与中资券商股领涨。** SK海力士将每日回购规模由35万股增至70万股，中芯国际涨6.37%、华虹宏力涨5.63%，中金公司涨超5%；科网股分化，联想涨超2%、小米跌超4%。（来源：[新浪财经](https://finance.sina.com.cn/stock/hkstock/marketalerts/2026-11-30/doc-inkanstp3329430.shtml)｜时间：11月30日12时）

"""
assert anchor in s, "anchor missing"
assert "恒生指数涨0.78%" not in s
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))