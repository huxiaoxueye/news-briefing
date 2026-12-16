# -*- coding: utf-8 -*-
import io, re, sys

P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-04.md"
s = io.open(P, encoding="utf-8").read()
orig = s
rep = []

def R(old, new, cnt=1):
    global s
    n = s.count(old)
    if n != cnt:
        rep.append(("MISS", n, old[:50]))
        return
    s = s.replace(old, new)
    rep.append(("OK", n, old[:40]))

# 1 速览第4条 亿纬锂能 转载后缀
R("（[腾讯新闻](https://news.qq.com/rain/a/20261204A05XD700)｜12月4日）",
  "（[21世纪经济报道·腾讯新闻](https://news.qq.com/rain/a/20261204A05XD700)｜12月4日）")

# 2 速览第5条 小鹏 转载后缀
R("（[腾讯新闻](https://news.qq.com/rain/a/20261204A04PEC00)｜12月4日）",
  "（[每日经济新闻·腾讯新闻](https://news.qq.com/rain/a/20261204A04PEC00)｜12月4日）")

# 3 速览第7条 补年份 + 压字数
R("**日本对华热镀锌钢反倾销税12月3日生效，税率50.1%至55.3%。** 有效期五年至2031年12月2日，韩国产品适用29.2%至38.0%。",
  "**日本对华热镀锌钢反倾销税2026年12月3日生效，税率50.1%—55.3%。** 有效期至2031年12月2日，韩国适用29.2%—38.0%。")

# 4 商务部指南 cls -> 人民网
R("（来源：[财联社](https://www.cls.cn/detail/2552577)｜发布：12月4日）",
  "（来源：[人民网](https://finance.people.com.cn/n1/2026/1204/c1004-40845406.html)｜发布：12月4日）")

# 5 固态电池国标 cls -> 中国基金报
R("（来源：[财联社](https://www.cls.cn/detail/2552577)｜发布：12月4日）",
  "（来源：[中国基金报](https://www.chnfund.com/article/7e93ffe9-4e21-bccb-e83c-3a254bbdd780)｜发布：12月4日）")

# 6 Nscale cls -> 界面新闻·腾讯新闻
R("（来源：[财联社](https://www.cls.cn/detail/2552577)｜12月4日）",
  "（来源：[界面新闻·腾讯新闻](https://news.qq.com/rain/a/20261204A05PGF00)｜12月4日）")

# 7 特斯拉 AI4.5 -> 澎湃新闻
R("（来源：[网易](https://www.163.com/dy/article/LD9SESE00534A4SC.html)｜12月4日）\n\n- **数据港",
  "（来源：[澎湃新闻](https://m.thepaper.cn/newsDetail_forward_34613807)｜12月4日）\n\n- **数据港")

# 8 Waymo -> 界面新闻·东方财富
R("（来源：[网易](https://www.163.com/dy/article/LD9SESE00534A4SC.html)｜12月4日）\n\n- **【未证实】Meta",
  "（来源：[界面新闻·东方财富](https://finance.eastmoney.com/a/202612043947199240.html)｜12月4日）\n\n- **【未证实】Meta")

# 9 Meta -> 财联社·腾讯新闻
R("（来源：[网易](https://www.163.com/dy/article/LD9SESE00534A4SC.html)｜12月4日）\n\n- **【未证实】英国AI云服务商",
  "（来源：[财联社·腾讯新闻](https://news.qq.com/rain/a/20261203A05P2100)｜12月3日）\n\n- **【未证实】英国AI云服务商")

# 10 谷歌 -> 央视财经·腾讯新闻
R("（来源：[网易](https://www.163.com/dy/article/LD9SESE00534A4SC.html)｜12月4日）",
  "（来源：[央视财经·腾讯新闻](https://news.qq.com/rain/a/20261203A0AWCI00)｜12月3日）")

# 11 基辅 换源并校正口径
R("**基辅连续第三天遭空袭至少8人死亡，俄因「对话记录」召见英法大使**：法新社报道，基辅奥伯隆区一处购物中心遇袭造成4人丧生，联合国称这是2022年以来基辅遭受的最猛烈攻击之一。俄方召见英法驻俄大使，起因是一份据称是马克龙与英国首相的对话记录，拉夫罗夫称「有充分理由相信是真的」但未提供证据，英法均指其伪造。德国宣布再提供IRIS-T SLM防空导弹。（来源：[中央社](https://www.cna.com.tw/news/aopl/202612040049.aspx)｜12月4日）",
  "**俄军连续第三天空袭基辅，奥伯隆区购物中心遇袭致5死29伤**：乌方称购物中心屋顶被炸出大洞、结构严重损毁，死亡人数由4人上调至5人；市中心英国大使官邸与德国使馆亦在袭击中受损。德国宣布再提供IRIS-T SLM防空导弹，并召见俄驻德大使。俄外交部另就一份网传马克龙与英国首相通话记录召见英法驻俄大使，拉夫罗夫称「有充分理由相信是真的」但未提供证据，英法均指其伪造。（来源：[中新社·腾讯新闻](https://news.qq.com/rain/a/20261203A0FGMT00)、[俄罗斯卫星通讯社](https://sputniknews.cn/20261204/1074473462.html)｜12月3日）")

# 12 锡轧制品 窗口误判
R("维持紧急情况认定并追溯至6月23日", "维持紧急情况认定并追溯至调查启动前90日")

# 13 KOSPI 窗口误判
R("较11月25日收盘低位上涨约21%", "较11月下旬收盘低位上涨约21%")

# 14 上海证券报·东方财富 后缀
R("（来源：[上海证券报](https://finance.eastmoney.com/a/202612043947502847.html)｜发布：12月4日）",
  "（来源：[上海证券报·东方财富](https://finance.eastmoney.com/a/202612043947502847.html)｜发布：12月4日）")
R("（来源：[上海证券报](https://finance.eastmoney.com/a/202612043947504982.html)｜发布：12月4日）",
  "（来源：[上海证券报·东方财富](https://finance.eastmoney.com/a/202612043947504982.html)｜发布：12月4日）")
R("（来源：[上海证券报](https://finance.eastmoney.com/a/202612043947503659.html)｜发布：12月4日）",
  "（来源：[上海证券报·东方财富](https://finance.eastmoney.com/a/202612043947503659.html)｜发布：12月4日）")
R("（来源：[上海证券报](https://finance.eastmoney.com/a/202612043947497613.html)｜发布：12月4日）",
  "（来源：[上海证券报·东方财富](https://finance.eastmoney.com/a/202612043947497613.html)｜发布：12月4日）")

# 15 北京科锐 巨潮PDF -> 上海证券报电子版
R("（来源：[巨潮资讯](https://static.cninfo.com.cn/finalpage/2026-12-04/1225705131.PDF)｜12月4日）",
  "（来源：[上海证券报](https://paper.cnstock.com/html/2026-12/04/content_2297764.htm)｜见报：12月4日）")

io.open(P, "w", encoding="utf-8").write(s)
for st, n, t in rep:
    print(st, n, t)