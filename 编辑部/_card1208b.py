# -*- coding: utf-8 -*-
import io
p = '07_临时/日复盘卡_2026-12.md'
s = io.open(p, encoding='utf-8').read()
old = '| 2026-12-08 午报 | 待填 | 1/1 | 待填 |'
row = ('| 2026-12-08 午报 | 1/1（12:30 finish 推送） | 1/1 | 0／0（机检 A0/B0；83/83 唯一链接全 200、内容确认 75/83，'
       '8 条巨潮 PDF 已逐份核金额股数；正文 88 条、速览 8 条、19255 字；'
       '**尾部 12:10—12:20 补入 8 条硬增量**：港股官方午盘、ITER诊断屏蔽模块、微软AI策略、300%关税、英伟达10-Q、乳业提质升级、AI发现ECC漏洞、物理AI主线、天数智芯GPU直通；'
       '**12:19 发现速览第6条商飞250架在正文无对应条 A 级隐患，已补条修复**） |')
assert s.count(old) == 1
s = s.replace(old, row)
io.open(p, 'w', encoding='utf-8').write(s)
print('card filled')
