# -*- coding: utf-8 -*-
import io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

P = r"05_归档/2026-12/新闻早报_2026-12-04.md"
s = open(P, encoding='utf-8').read()

old = "4. **美股道指跌0.20%报51156.87点，终结七连涨；纳指涨0.34%，费半涨3.9%。** 存储、量子计算、网安股全线走强。（[中国金融信息网](https://www.cnfin.com/yw-lb/detail/20261204/4504395_1.html)｜美东12月3日收盘）"
new = "4. **美股道指跌0.20%报51156.87点，终结七连涨；纳指涨0.34%，费半涨3.9%。** 存储、量子计算、网安股全线走强。（[东方财富](https://finance.eastmoney.com/a/202612043946973928.html)｜美东12月3日收盘）"

if old not in s:
    print("MISS")
else:
    s = s.replace(old, new)
    open(P, 'w', encoding='utf-8').write(s)
    print("ok")
    # 复核唯一链接数
    links = re.findall(r"\]\((https?://[^)]+)\)", s)
    print("链接", len(links), "唯一", len(set(links)))