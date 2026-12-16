# -*- coding: utf-8 -*-
import io, sys
sys.stdout.reconfigure(encoding='utf-8')
P = '05_归档/2026-12/新闻晚报_2026-12-03.md'
L = io.open(P, encoding='utf-8').read().split('\n')

# ---------- 3. 国际新闻：英伟达·迈络思秘密协议（真正漏采） ----------
nv = ('- **美议员称英伟达为获批收购迈络思承诺不将关键技术移美，公司拒绝置评**：12月3日路透社报道，'
      '美国众议院中国问题特别委员会主席穆勒纳尔称，英伟达总法律顾问蒂姆·泰特在闭门国会面谈中披露该协议，'
      '未说明涵盖哪些技术、留存地与承诺是否仍有效。2020年4月中国批准该70亿美元交易时附加七项条件，'
      '其中两项保密；2024年12月中国启动反垄断调查，九个月后初步认定违反反垄断法与并购批准条款，最终结果未公布。'
      '（来源：[中财网](https://www.cfi.cn/p20261203000519.html)｜12月3日）')

idx = None
for i, l in enumerate(L):
    if l.startswith('- **西班牙人民党与呼声党启动组阁谈判'):
        idx = i
        break
assert idx, '西班牙锚点未找到'
L.insert(idx, nv)

# ---------- 4. 国际新闻：Terafab 仍将签巨额设备合同（早报只报延误与英特尔代工，本条为反向增量） ----------
tf = ('- **Terafab进度延迟但不调时间表，拟向阿斯麦订购最多100台EUV、总额或达400亿美元**：12月3日财联社报道，'
      '至少一台原定今年底交付的EUV已推迟至2027年初；Terafab告知阿斯麦2030年前或需100台，单台约4亿美元。'
      '阿斯麦2025年全球仅交付48台，内部预测未纳入该订单。Terafab目标2027年中试产、2028年三季度量产，'
      '2032年月产100万片晶圆。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261203A07LJR00)｜12月3日）')

idx2 = None
for i, l in enumerate(L):
    if l.startswith('- **加沙强降雨致1名儿童死亡'):
        idx2 = i
        break
assert idx2, '加沙锚点未找到'
L.insert(idx2, tf)

io.open(P, 'w', encoding='utf-8').write('\n'.join(L))
print('已补入迈络思、Terafab 两条')