# -*- coding: utf-8 -*-
import io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

P = r"05_归档/2026-12/新闻早报_2026-12-04.md"
lines = open(P, encoding='utf-8').read().split('\n')

lines[52] = '''- **中物联测算2026年医药流通市场规模约2.98万亿元，同比增长0.74%**：中国物流与采购联合会12月3日在第十三届中国医药物流与供应链年会上介绍，2026年医药产业发展整体平稳，医药流通行业市场规模约2.98万亿元、同比增0.74%，医药物流总费用约1021亿元、增0.11%。今年1—11月共批准上市1类创新药74个、创新医疗器械62个。总经济师崔忠付提出，要聚焦耗材等“卡脖子”环节加快国产替代。（来源：[证券时报网](https://www.stcn.com/article/detail/4364771.html)｜发布：12月3日）'''

def cnt(it):
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))

print(53, cnt(lines[52]))
open(P, 'w', encoding='utf-8').write('\n'.join(lines))