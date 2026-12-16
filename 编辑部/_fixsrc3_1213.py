# -*- coding: utf-8 -*-
p = "05_归档/2026-12/新闻晚报_2026-12-13.md"
lines = open(p, encoding="utf-8").read().split("\n")

def repl_line(lineno, old, new):
    i = lineno - 1
    if old not in lines[i]:
        print("WARN 未命中行", lineno, old[:50])
    else:
        lines[i] = lines[i].replace(old, new)

# 49 个人消费贷贴息 -> 中国政府网专文(用财政部官网双贴息方案 momentum) 用新华财经
repl_line(49, "[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)",
          "[新华财经](https://www.cnfin.com/yw-lb/detail/20261213/4508261_1.html)")
# 61 海南封关 -> 腾讯新闻专文(财联社周末前瞻)用大智慧原文? 换 gov 系媒体：中国证券报网
repl_line(61, "[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)",
          "[腾讯新闻·陆家嘴财经早餐](https://news.qq.com/rain/a/20261213A04LC800)")
# 63 山东座谈会 -> 证券时报专文(周末要闻)用 stcn 3539528 (此时何立峰已换走, 该链接仅剩此1条)
repl_line(63, "[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)",
          "[证券时报](https://stcn.com/article/detail/3539528.html)")
# 85 社融 -> stcn 3538007 专文
repl_line(85, "[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)",
          "[证券时报](https://stcn.com/article/detail/3538007.html)")
# 109 晶华微 -> 东财专文
repl_line(109, "[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)",
          "[东方财富](https://finance.eastmoney.com/a/202612133954235724.html)")
# 119 天普股份(先确认) -> 保留巨潮PDF, 去掉汇编页前缀标注; 换财联社单源
repl_line(119, "[周末要闻汇总](https://news.qq.com/rain/a/20261213A0A74S00)",
          "[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)")
# 127 OpenAI IPO 05RZP00 -> 换到财联社专文 detail
repl_line(127, "[财联社](https://news.qq.com/rain/a/20261212A05RZP00)",
          "[腾讯新闻](https://news.qq.com/rain/a/20261212A05RZP00)")
# 131 Anthropic -> 保留新闻妹平台自采, 标腾讯新闻(合规)
repl_line(131, "（来源：[腾讯新闻](https://news.qq.com/rain/a/20261212A05RZP00)｜发布：12月13日）",
          "（来源：[腾讯新闻](https://news.qq.com/rain/a/20261212A05RZP00)｜发布：12月12日）")

open(p, "w", encoding="utf-8").write("\n".join(lines))
print("done")
