# -*- coding: utf-8 -*-
p = "05_归档/2026-12/新闻晚报_2026-12-13.md"
lines = open(p, encoding="utf-8").read().split("\n")
repl = {
    11: [("stcn.com/article/detail/3539528.html", "www.stcn.com/article/detail/4378276.html")],
    41: [("https://news.qq.com/rain/a/20261213A04LC800", "https://news.qq.com/rain/a/20261213A06MEQ00"),
         ("[腾讯新闻·陆家嘴财经早餐]", "[中新经纬·腾讯新闻]")],
    55: [("https://news.qq.com/rain/a/20261213A04LC800", "https://www.cnr.cn/jingji/gundong/20261213/t20261213_527902215.shtml"),
         ("[腾讯新闻·陆家嘴财经早餐]", "[央广网]")],
    59: [("https://news.qq.com/rain/a/20261213A04LC800", "https://www.thepaper.cn/newsDetail_forward_34669752"),
         ("[腾讯新闻·陆家嘴财经早餐]", "[澎湃新闻]")],
    99: [("https://www.cls.cn/detail/2560722", "https://finance.eastmoney.com/a/202612133954344063.html"),
         ("[财联社]", "[财联社·东方财富]")],
    103: [("https://www.cls.cn/detail/2560722", "https://finance.eastmoney.com/a/202612133954346223.html"),
          ("[财联社]", "[财联社·东方财富]")],
    105: [("https://www.cls.cn/detail/2560722", "https://finance.eastmoney.com/a/202612133954346348.html"),
          ("[财联社]", "[财联社·东方财富]")],
}
for ln, subs in repl.items():
    i = ln - 1
    for a, b in subs:
        if a not in lines[i]:
            print("WARN 未命中 行", ln, a)
        lines[i] = lines[i].replace(a, b)
text = "\n".join(lines)
text = text.replace("[腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)",
                    "[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)")
text = text.replace("[央视新闻·腾讯新闻](https://news.qq.com/rain/a/20261213A017AK00)",
                    "[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A017AK00)")
text = text.replace("[腾讯新闻·陆家嘴财经早餐](https://news.qq.com/rain/a/20261213A04LC800)",
                    "[Wind万得·腾讯新闻](https://news.qq.com/rain/a/20261213A04LC800)")
open(p, "w", encoding="utf-8").write(text)
print("替换完成")
