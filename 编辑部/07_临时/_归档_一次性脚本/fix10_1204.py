# -*- coding: utf-8 -*-
import io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

P = r"05_归档/2026-12/新闻早报_2026-12-04.md"
lines = open(P, encoding='utf-8').read().split('\n')

lines[68] = '''- **美股三大指数涨跌不一，费城半导体指数涨3.9%，道指终结七连涨**：美东12月3日，道指跌100.45点报51156.87点、跌幅0.20%，标普500涨0.06%报7405.98点，纳指涨0.34%报24773.02点。存储与光通信板块大涨，闪迪涨12.27%、AMD涨7.14%、SK海力士涨6.88%；量子计算与网安股走强，Palo Alto涨14.17%。加密概念股下挫，Strategy跌15.49%。（来源：[东方财富](https://finance.eastmoney.com/a/202612043946973928.html)｜美东12月3日收盘）'''

def cnt(it):
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))

print(69, cnt(lines[68]))
open(P, 'w', encoding='utf-8').write('\n'.join(lines))