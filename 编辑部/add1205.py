# -*- coding: utf-8 -*-
import io, sys

P = "05_归档/2026-12/新闻午报_2026-12-05.md"
s = io.open(P, encoding="utf-8").read()
orig = len(s)

# 1) 四节行业动态：插在牧星智能条之后
anchor4 = "（来源：[科创板日报](https://www.chinastarmarket.cn/detail/2553746)｜12月5日）\n"
add4 = ("\n- **乘联分会崔东树：1—10月中国自主品牌海外可统计销量481万台、同比增71%**："
        "10月单月中国海外市场自主品牌销量53.1万台、同比增48%；2025年中国自主车企在可统计地区当地销量354万台、同比增28%。"
        "口径为乘联分会可统计市场零售，非海关出口口径，不含无法统计地区。（来源：[东方财富](https://finance.eastmoney.com/a/202612053948392847.html)｜12月5日11:33）\n")
if anchor4 not in s:
    print("MISS anchor4"); sys.exit(1)
s = s.replace(anchor4, anchor4 + add4, 1)

# 2) 六节财经新闻：插在经合组织条之后
anchor6 = "报告同时提示日本通胀压力与财政扩张的可持续性问题。（来源：[东方财富](https://finance.eastmoney.com/a/202612053948390090.html)｜12月5日10:53）\n"
add6 = ("\n- **加密货币全线暴跌，比特币一度跌破4.2万美元、年内跌约50%，24小时52万人爆仓**："
        "北京时间12月5日，比特币跌破5万美元后直线跳水，报43779.9美元、跌近17%；以太坊、SOL、XRP、BNB、狗狗币分别跌超14%、19%、16%、18%、21%。"
        "CoinGlass数据显示近24小时全网近52万人爆仓，爆仓总金额近38亿美元。诱因为投资者担忧量子计算威胁现有加密技术，"
        "Glassnode称约720万枚比特币存于公钥已暴露地址、占流通量近三分之一。（来源：[东方财富](https://finance.eastmoney.com/a/202612053948390764.html)｜12月5日10:48）\n")
if anchor6 not in s:
    print("MISS anchor6"); sys.exit(1)
s = s.replace(anchor6, anchor6 + add6, 1)

# 回填文末链接数
import re
n = len(set(re.findall(r"\]\((http[^)]+)\)", s)))
s = re.sub(r"\d+条唯一链接", "%d条唯一链接" % n, s)

io.open(P, "w", encoding="utf-8").write(s)
print("ok orig=%d new=%d links=%d" % (orig, len(s), n))