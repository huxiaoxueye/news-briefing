# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻晚报_2026-12-10.md"
s = io.open(p, encoding="utf-8").read()

# 正文：改挂腾讯新闻（平台自采，全文转载商务部答问），标注不再声称官方机构
old = "（来源：[商务部网站·东方财富](https://finance.eastmoney.com/a/202612103952559448.html)｜12月10日20:38）"
new = "（来源：[腾讯新闻](https://news.qq.com/rain/a/20261210A0EBD900)｜12月10日20:38）"
assert old in s, "正文标注未匹配"
s = s.replace(old, new, 1)
print("正文标注已改")

# 速览第6条
old6 = "（[商务部网站·东方财富](https://finance.eastmoney.com/a/202612103952559448.html)｜12月10日20:38）"
new6 = "（[腾讯新闻](https://news.qq.com/rain/a/20261210A0EBD900)｜12月10日20:38）"
assert old6 in s, "速览标注未匹配"
s = s.replace(old6, new6, 1)
print("速览标注已改")

# A级：声明 51 -> 52
s = s.replace("（51条唯一链接均返回 200）", "（52条唯一链接均返回 200）")
print("声明改52")

io.open(p, "w", encoding="utf-8").write(s)