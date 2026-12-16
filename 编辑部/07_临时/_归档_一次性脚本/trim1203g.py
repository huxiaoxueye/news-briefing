# -*- coding: utf-8 -*-
import re, io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before = len(s)

def replace_line(start_marker, new_text):
    global s
    i = s.find(start_marker)
    assert i >= 0, start_marker[:20]
    j = s.find("\n\n", i)
    s = s[:i] + new_text + s[j:]

replace_line("- **国内商品期市午盘多数上涨",
 "- **国内商品期市午盘多数上涨，钯涨超9%、沪银涨超6%，燃油纸浆跌超2%**："
 "截至11:30，铂涨超5%、碳酸锂涨超4%，沪锡、苯乙烯、氢氧化锂、多晶硅涨超2%，"
 "沪铜、沪金、玻璃涨超1%；跌幅方面燃油、纸浆、苹果跌超2%，沪镍、沥青、沪铝跌超1%。"
 "贵金属与铂族金属同步拉升，钯、铂、沪银领涨全市场。"
 "（来源：[中国证券网](https://www.cnstock.com/commonDetail/837773)｜发布：12月3日 11:30午盘）")

replace_line("- **港股午盘恒指跌0.84%",
 "- **港股午盘恒指跌0.84%报22472.38点，恒生科技跌0.69%，生物医药逆势走强**："
 "国企指数跌1.22%，科网股普跌，小米、美团、百度跌超2%；康方生物涨超8%领跑，"
 "博彩股受跨境赌博防治条例出炉压制，永利澳门跌超3%，理想汽车跌近3%。"
 "（来源：[新浪财经](https://finance.sina.com.cn/stock/hkstock/marketalerts/2026-12-03/doc-inkavqek9042849.shtml)｜发布：12月3日 12:00午间收盘）")

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)
print("len %d -> %d | uniq %d" % (before, len(s), uniq))
for m in re.finditer(r"^- \*\*(国内商品期市午盘多数上涨|港股午盘恒指)", s, re.M):
    i = m.start(); j = s.find("\n\n", i)
    seg = s[i:j]
    body = re.sub(r"（来源：.*?）$", "", seg)
    body = re.sub(r"^\- \*\*.+?\*\*：", "", body)
    print(m.group(1), "正文约", len(body), "字")
assert len(s) < before
print("ASSERT OK")