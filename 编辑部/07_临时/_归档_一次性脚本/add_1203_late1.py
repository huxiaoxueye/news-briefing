# -*- coding: utf-8 -*-
"""读者补采：把八条线索里未覆盖的补入 12-03 晚报。"""
import io, sys
sys.stdout.reconfigure(encoding='utf-8')
P = '05_归档/2026-12/新闻晚报_2026-12-03.md'
L = io.open(P, encoding='utf-8').read().split('\n')

# ---------- 1. 财经新闻：港交所讨论延长交易时段（真正漏采） ----------
hk = ('- **港交所就增设早间与晚间交易时段征询意见，早6时至9时、晚6时至翌日凌晨1时**：12月3日刊发'
      '《香港证券市场的延长交易时段》讨论文件，讨论期至2027年1月29日。行政总裁陈翊庭称，早间、晚间、'
      '两者同时增设、维持现状四个方向均开放讨论；初期拟仅涵盖恒指成分股等高流动性证券，中介机构可自行决定是否参与。'
      '现行开市前、持续交易（含午休）与收市竞价时段预计维持不变。（来源：[中国经济网]'
      '(https://www.ce.cn/xwzx/gnsz/gdxw/202612/t20261203_3319253.shtml)｜12月3日）')

idx = None
for i, l in enumerate(L):
    if l.startswith('- **30年期国债收益率盘中下探2%'):
        idx = i
        break
assert idx, '锚点未找到'
L.insert(idx, hk)

# ---------- 2. 科技创新：DeepSeek 开源昇腾生产级推理代码（午报只报数据，本条为开源与可复用边界） ----------
ds = ('- **DeepSeek开源DeepInfer昇腾版生产级推理代码，只支持昇腾950与V4.1-Flash单一模型**：12月1日晚开源，'
      '覆盖核心算子、通信与内存管理、推理流程与任务调度。官方数据：昇腾950DT-PC16 UBL128机型上平均输入98K Tokens，'
      'P50首字时延277毫秒、单流138 Tokens/s、闲时每卡每小时收入118元。开源的是离线推理框架，'
      'KV Cache管理、Prefill/Decode跨机分离与跨副本负载均衡不在范围内。（来源：[腾讯新闻]'
      '(https://news.qq.com/rain/a/20261203A01IBE00)｜12月3日）')

idx2 = None
for i, l in enumerate(L):
    if l.startswith('- **AWS发布Ergo开源权重模型'):
        idx2 = i
        break
assert idx2, 'AWS 锚点未找到'
L.insert(idx2, ds)

io.open(P, 'w', encoding='utf-8').write('\n'.join(L))
print('已补入港交所、DeepSeek 两条')