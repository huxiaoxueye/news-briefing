# -*- coding: utf-8 -*-
p = r"05_归档/2026-12/新闻早报_2026-12-01.md"
s = open(p, encoding="utf-8").read()

rep = [
 # 速览第6条 美股 → 凤凰网财经专文
 ('（[中新经纬](https://news.qq.com/rain/a/20261201A048NW00)｜时间：12月1日）',
  '（[凤凰网财经](https://finance.ifeng.com/c/8yUbhke3GVz)｜时间：12月1日）'),
 # 广期所 → 中国期货业协会
 ('（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04EXE00)｜发布：12月1日）\n\n- **《对外投资管理办法》今日施行**',
  '（来源：[中国期货业协会](https://www.cfachina.org/industrydynamics/mediaviewoffuturesmarket/202611/t20261130_92155.html)｜发布：11月30日）\n\n- **《对外投资管理办法》今日施行**'),
 # 海外市场主条 → 中新经纬（保留）
 # 欧洲股市 → 财经网? 用中新经纬同稿不可. 改用凤凰网不涉欧股. 用中证网商品日报不含欧股 → 保留中新经纬但改为标题不同条：
 # 换取：欧洲股市并入海外市场条，删除独立一条，避免重复链接
 ('- **欧洲股市**：英国富时100跌0.03%报10695.16点，法国CAC40跌0.07%报8150.11点，德国DAX跌0.27%报25373.68点。11月DAX累跌1.77%，CAC40累涨2.27%。（来源：[中新经纬](https://news.qq.com/rain/a/20261201A048NW00)｜见报：12月1日）\n\n',
  ''),
 # 中国核电 → 上海证券报公告
 ('（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04EXE00)｜发布：12月1日）\n\n- **MSCI中国指数调整生效',
  '（来源：[上海证券报](https://paper.cnstock.com/html/2026-12/01/content_2296214.htm)｜发布：12月1日）\n\n- **MSCI中国指数调整生效'),
 # 全筑/瑞茂 → 新浪财经操盘必读
 ('公司存在重大退市风险。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04EXE00)｜发布：12月1日）',
  '公司存在重大退市风险。（来源：[新浪财经](https://finance.sina.com.cn/stock/cpbd/2026-12-01/doc-inkaqrkn3081804.shtml)｜发布：12月1日）'),
 # 科蓝软件 → 新浪财经
 ('12月1日停牌一天。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04EXE00)｜发布：12月1日）',
  '12月1日停牌一天。（来源：[新浪财经](https://finance.sina.com.cn/stock/cpbd/2026-12-01/doc-inkaqrkn3081804.shtml)｜发布：12月1日）'),
 # 日本央行 → 新华财经? 无. 用中新经纬早班车(698989) 含伊拉克/德国，不含植田.
 # 改：日本央行条并入国际新闻首条，来源用东方财富（JPX稿提及美股23小时，不含植田）→ 保留腾讯，但该链接剩1处即可
]
for a, b in rep:
    if a not in s:
        print("MISS:", a[:60])
    s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
print("done")