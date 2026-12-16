# -*- coding: utf-8 -*-
p = r"05_归档/2026-12/新闻早报_2026-12-01.md"
s = open(p, encoding="utf-8").read()

# 亚洲股市改挂 JPX 独立稿（避免 698989 三处 & 04EXE00 两处）
rep = [
 ('- **亚洲股市**：11月30日日经225指数收涨2.32%报60070.75点，韩国KOSPI指数收涨6.21%报5221.17点；日本交易所集团正研究延长交易时间。（来源：[中新经纬](https://www.jwview.com/jingwei/html/12-01/698989.shtml)｜见报：12月1日）',
  '- **亚洲股市**：11月30日日经225指数收涨2.32%报60070.75点，韩国KOSPI指数收涨6.21%报5221.17点。（来源：[新浪财经](https://finance.sina.com.cn/stock/cpbd/2026-12-01/doc-inkaqrkn3081804.shtml)｜见报：12月1日）'),
 # 科蓝软件 → 新浪（合并进"停牌"条，避免重复）
 ('- **科蓝软件12月2日复牌并变更为ST科蓝**：公司及相关当事人收到北京证监局行政处罚事先告知书，认定2020年、2022年年报存在虚假记载，12月1日停牌一天。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04EXE00)｜发布：12月1日）\n\n',
  ''),
 # 把科蓝并入全筑那条
 ('公司存在重大退市风险。（来源：[新浪财经](https://finance.sina.com.cn/stock/cpbd/2026-12-01/doc-inkaqrkn3081804.shtml)｜发布：12月1日）',
  '公司存在重大退市风险。同日，科蓝软件公告2020年、2022年年报存在虚假记载，12月1日停牌一天、12月2日复牌并变更为ST科蓝。（来源：[新浪财经](https://finance.sina.com.cn/stock/cpbd/2026-12-01/doc-inkaqrkn3081804.shtml)｜发布：12月1日）'),
 # 日本央行条改挂 JPX 稿? 不含植田。用 04EXE00（现仅1处）
 ('（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04EXE00)｜见报：12月1日）',
  '（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04EXE00)｜见报：12月1日）'),
]
for a,b in rep:
    if a not in s: print("MISS:", a[:50])
    s = s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
print("ok")