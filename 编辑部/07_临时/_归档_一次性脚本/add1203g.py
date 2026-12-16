# -*- coding: utf-8 -*-
import re, io, sys

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before_len = len(s)
before_links = len(re.findall(r"\]\((https?://[^\)]+)\)", s))

anchor = "- **LME期锡涨4.39%报42715美元/吨领涨"

new1 = ("- **国内商品期市午盘多数上涨，钯涨超9%、沪银涨超6%，燃油纸浆跌超2%**："
        "截至11:30，铂涨超5%、碳酸锂涨超4%，沪锡、纯苯、氢氧化锂、多晶硅涨超2%，沪铜、沪金、玻璃涨超1%；"
        "跌幅方面燃油、纸浆、苹果跌超2%，沪镍、沥青、沪铝跌超1%。碳酸锂主连报涨4.24%，"
        "贵金属与铂族金属同步拉升，钯主连涨9.03%、铂主连涨5.09%。"
        "（来源：[中国证券网](https://www.cnstock.com/commonDetail/837773)｜发布：12月3日 11:30午盘）\n\n")

new2 = ("- **港股午盘恒指跌0.84%报22472.38点，恒生科技跌0.69%，生物医药逆势走强**："
        "国企指数跌1.22%，科网股普跌，小米、美团、百度跌超2%；康方生物涨超8%领跑生物医药，"
        "博彩股永利澳门跌超3%，理想汽车跌近3%。市场人士归因于跨境赌博防治条例出炉对博彩板块的压制，"
        "以及隔夜美股资金转向医药健康等防御方向。"
        "（来源：[新浪财经](https://finance.sina.com.cn/stock/hkstock/marketalerts/2026-12-03/doc-inkavqek9042849.shtml)｜发布：12月3日 12:00午间收盘）\n\n")

i = s.find(anchor)
if i < 0:
    print("anchor not found"); sys.exit(1)
# 插到 LME 条之后（该条以 \n\n 结束）
j = s.find("\n\n", i)
s = s[:j+2] + new1 + new2 + s[j+2:]

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)

io.open(p, "w", encoding="utf-8").write(s)
after_len = len(s)
cnt1 = s.count("国内商品期市午盘多数上涨")
cnt2 = s.count("港股午盘恒指跌0.84%")
print("len %d -> %d (delta %d)" % (before_len, after_len, after_len-before_len))
print("links %d -> %d" % (before_links, len(re.findall(r"\]\((https?://[^\)]+)\)", s))))
print("uniq %d | cnt1=%d cnt2=%d" % (uniq, cnt1, cnt2))
assert after_len > before_len and cnt1 == 1 and cnt2 == 1
print("ASSERT OK")