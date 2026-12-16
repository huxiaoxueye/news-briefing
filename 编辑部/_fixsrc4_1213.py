# -*- coding: utf-8 -*-
p = "05_归档/2026-12/新闻晚报_2026-12-13.md"
lines = open(p, encoding="utf-8").read().split("\n")

def rep(lineno, old, new):
    i = lineno - 1
    if old not in lines[i]:
        print("WARN 未命中行", lineno, old[:60])
    else:
        lines[i] = lines[i].replace(old, new)

# 49 个人消费贷贴息：新华财经早报(共用) -> 财政部官网专文
rep(49, "[新华财经](https://www.cnfin.com/yw-lb/detail/20261213/4508261_1.html)",
       "[财政部](https://www.mof.gov.cn/zhengwuxinxi/caizhengxinwen/202612/t20261212_4006396.htm)")
# 73 潘建伟：新华财经早报(共用) -> 上证报专文
rep(73, "[新华财经](https://www.cnfin.com/yw-lb/detail/20261213/4508261_1.html)",
       "[上海证券报·中国证券网](https://www.cnstock.com/commonDetail/842043)")
# 61 海南封关：A04LC800(Wind万得标注) -> 证券时报盘前专文(3539867, 含海南封关)
rep(61, "[腾讯新闻·陆家嘴财经早餐](https://news.qq.com/rain/a/20261213A04LC800)",
       "[腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)")

open(p, "w", encoding="utf-8").write("\n".join(lines))
print("done")
