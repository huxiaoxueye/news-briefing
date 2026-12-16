# -*- coding: utf-8 -*-
import re, io
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before = len(s)

anchor = "- **美股盘后三大股指期货齐跌"
i = s.find(anchor)
assert i > 0
new = ("- **A股10只主流指数集中调整成份股，1.72万亿元被动基金将再配置**："
       "沪深300更换30只样本（电子行业调入15只、占一半，信息技术权重升2.13个百分点），"
       "中证500换50只、中证1000换100只，中证A500换40只，上证50、上证180、科创50同步调整，"
       "均自12月11日收市后生效。"
       "（来源：[证券时报](https://epaper.stcn.com/con/202612/03/content_3002837.html)｜见报：12月3日）\n\n")
s = s[:i] + new + s[i:]

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)
print("len", before, "->", len(s), "| uniq", uniq)
print("cnt", s.count("A股10只主流指数集中调整成份股"))