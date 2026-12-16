# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
anchor = '- **全国首批昇腾950DT落地大湾区'
assert s.count(anchor) == 1
new = '- **天数智芯发布基于ixfile的GPU存储直通方案，长上下文TTFT最高加速21.31倍**：方案实现NVMe SSD与GPU显存直传、不经主机内存中转，聚焦Prefill复用的大块KV搬运。与MiniMax近期开源的MFlashKV（面向Decoding）形成技术路径互补，共同指向降低HBM/DRAM依赖的KV Cache分层体系。（来源：[东方财富·科创板日报](https://finance.eastmoney.com/a/202612083949905172.html)｜12月8日12:19）\n\n'
s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('added')
