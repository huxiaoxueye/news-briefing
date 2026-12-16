# -*- coding: utf-8 -*-
import io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

P = r"05_归档/2026-12/新闻早报_2026-12-04.md"
lines = open(P, encoding='utf-8').read().split('\n')

lines[108] = '''- **欧盟初步认定Meta违反《数字服务法》，罚款上限为全球年营业额6%**：欧盟委员会12月3日公报称，Meta未能充分评估和降低Instagram与Facebook传播诈骗广告的风险，数百万条诈骗广告累计展示数十亿次，部分利用AI生成冒充公众人物；Meta亦未有效识别大量发布诈骗广告的账户，未提供足够举报工具。若最终确认，可处以其全球年营业额最高6%的罚款。Meta称坚决反对该指控，2025年删除超1.59亿条诈骗广告。（来源：[国际在线](https://news.cri.cn/20261204/1a4c9375-317d-4128-a70f-7b6ce4875710.html)｜发布：12月4日）'''

def cnt(it):
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))

print(109, cnt(lines[108]))
open(P, 'w', encoding='utf-8').write('\n'.join(lines))