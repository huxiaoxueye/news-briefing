# -*- coding: utf-8 -*-
import io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

P = r"05_归档/2026-12/新闻早报_2026-12-04.md"
lines = open(P, encoding='utf-8').read().split('\n')

lines[116] = '''- **后量子密码从“论文预警”进入“迁移倒计时”，但受益环节与A股炒作对象并不重合**：12月2日美国白宫、国安局与网络安全和基础设施安全局联合声明称，AI进展尚未对加密技术构成“即时且广泛威胁”，但国安局同日敦促国家安全系统加快迁移；苹果、微软、OpenAI等八家随即联署。美股网安股涨超13%、量子计算股涨超100%，比特币盘中跌14%；国盾量子三日涨超30%后公告前三季度仍亏4707万元，山石网科称抗量子密码未形成收入。前置受益是证书认证、密码整机与安全网关，而非“量子计算”标的。（来源：[中国证券网](https://www.cnstock.com/commonDetail/837854)｜12月3日）'''

def cnt(it):
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))

print(117, cnt(lines[116]))
open(P, 'w', encoding='utf-8').write('\n'.join(lines))