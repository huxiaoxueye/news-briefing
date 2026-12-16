# -*- coding: utf-8 -*-
import io, re

P = '05_归档/2026-12/新闻午报_2026-12-10.md'
s = io.open(P, encoding='utf-8').read()

m = re.search(r'- \*\*港股10日盘中.*?\n', s)
assert m, 'MISS hk'
new_hk = (
    '- **港股半日恒指微跌0.02%，恒生科技指数涨1.35%，芯片与AI概念领涨**：12月10日港股半日交易，'
    '恒生指数收报22439.6点、跌3.69点，恒生科技指数收报3570.41点、涨47.39点。恒指成分股中携程集团-S、'
    '海底捞、华润啤酒涨幅居前，友邦保险、中国石油股份、东方海外国际跌幅靠前；恒科成分股中天数智芯、'
    '壁仞科技、智谱涨幅居前。（来源：[东方财富](https://finance.eastmoney.com/a/202612103952170647.html)｜12月10日12:10）\n'
)
s = s[:m.start()] + new_hk + s[m.end():]
io.open(P, 'w', encoding='utf-8').write(s)

t = io.open(P, encoding='utf-8').read()
for para in t.split('\n'):
    if para.startswith('- **港股半日恒指'):
        n = len(re.sub(r'\s', '', re.sub(r'（来源：.*', '', para)))
        print(n, '字')
u = re.findall(r'https?://[^\s\)｜]+', t)
print('链接', len(u), '唯一', len(set(u)))