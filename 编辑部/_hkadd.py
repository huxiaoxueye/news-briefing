# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻午报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **股票型ETF近两月净申购近8000亿元"
i = s.index(anchor)
add = ("- **港股午盘恒指微跌0.03%、恒生科技指数涨0.51%**：恒指收报22266.78点、跌5.74点，恒生科技指数收报3486.92点、涨17.78点。"
       "成分股中华润啤酒、老铺黄金、周大福涨幅居前，中银香港、建设银行、舜宇光学科技跌幅靠前；恒生科技成分股 MINIMAX-W、携程集团、地平线机器人-W 领涨。"
       "（来源：[东方财富国际](https://finance.eastmoney.com/a/202612073948787439.html)｜12月7日12:10）\n\n")
s = s[:i] + add + s[i:]
io.open(p, "w", encoding="utf-8").write(s)
print("ok")