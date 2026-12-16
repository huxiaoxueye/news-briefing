# -*- coding: utf-8 -*-
import io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

P = r"05_归档/2026-12/新闻早报_2026-12-04.md"
lines = open(P, encoding='utf-8').read().split('\n')

# 69 美股：换成东方财富《全球市场》专文，补足数据
lines[68] = '''- **美股三大指数涨跌不一，费城半导体指数涨3.9%，道指终结七连涨**：美东12月3日，道指跌100.45点报51156.87点、跌幅0.20%，标普500涨0.06%报7405.98点，纳指涨0.34%报24773.02点。存储与光通信板块大涨，闪迪涨12.27%、AMD涨7.14%、SK海力士涨6.88%、美光涨5.78%；量子计算与网安股走强，Palo Alto涨14.17%、CrowdStrike涨13.53%。加密概念股大幅下挫，Strategy跌15.49%。（来源：[东方财富](https://finance.eastmoney.com/a/202612043946973928.html)｜美东12月3日收盘）'''

# 109 欧盟 Meta 条压缩
lines[108] = '''- **欧盟初步认定Meta违反《数字服务法》，罚款上限为全球年营业额6%**：欧盟委员会12月3日公报称，Meta未能充分评估和降低Instagram与Facebook传播诈骗广告的风险，数百万条广告累计展示数十亿次，部分利用AI生成冒充公众人物；Meta亦未有效识别发布诈骗广告的账户。若最终确认，可处全球年营业额最高6%罚款。Meta称反对该指控。（来源：[国际在线](https://news.cri.cn/20261204/1a4c9375-317d-4128-a70f-7b6ce4875710.html)｜12月4日）'''

def cnt(it):
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))

for n in (69, 109):
    print(n, cnt(lines[n - 1]))

open(P, 'w', encoding='utf-8').write('\n'.join(lines))