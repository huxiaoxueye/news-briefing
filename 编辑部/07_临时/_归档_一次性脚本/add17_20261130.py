# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

# 1) 宏观政策：第九届中国企业论坛
anchor1 = "- **证监会本周将组织首批基金公司上报场外股债恒定比例指数基金"
add1 = """- **第九届中国企业论坛11月30日在北京举行，主题为"中国企业：战略引领 向新向优"，会上将发布《中央企业高质量发展报告（2026）》与《中央企业海外发展报告（2026）》。** 国资委此前披露，去年以来各央企开展整合项目1100余个、涉及资产约6.8万亿元，其中战略性新兴产业领域380余个、占35%；到2030年央企战新产业增加值占比再提升5个百分点。（来源：[经济参考报](http://jjckb.xinhuanet.com/20261130/ebab1baa4ee64e5591c4c30c7a461270/c.html)｜时间：11月30日）

"""
assert anchor1 in s
s = s.replace(anchor1, add1 + anchor1, 1)

# 2) 财经新闻：23只ETF获批
anchor2 = "- **据Choice测算，9月28日至11月27日股票型ETF净流入"
add2 = """- **11月27日23只ETF集中获批，含10只科创创业半导体ETF、7只沪深港算力ETF、6只中证航运ETF，一周内完成受理与批复，单批次数量为近期之最。** 三条指数均为首次发行场内产品的新指数，沪深港算力ETF把港股与A股算力资产装进同一篮子。（来源：[证券时报](https://dengxiongying@stcn.com/article/detail/4358584.html)｜时间：11月30日）

"""
assert anchor2 in s
assert "23只ETF" not in s
s = s.replace(anchor2, add2 + anchor2, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))