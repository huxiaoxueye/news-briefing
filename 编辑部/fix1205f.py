# -*- coding: utf-8 -*-
import io, sys

P = "05_归档/2026-12/新闻午报_2026-12-05.md"
s = io.open(P, encoding="utf-8").read()
orig = len(s)

old = "CoinGlass称近24小时全网52万人爆仓、金额近38亿美元。诱因为担忧量子计算威胁现有加密技术，约720万枚比特币存于公钥已暴露地址、占流通量近三分之一。"
new = "CoinGlass称近24小时52万人爆仓、金额近38亿美元。诱因为担忧量子计算威胁加密技术，约720万枚比特币存于公钥已暴露地址、占比近三分之一。"

if old not in s:
    print("MISS"); sys.exit(1)
s = s.replace(old, new, 1)

io.open(P, "w", encoding="utf-8").write(s)
print("ok orig=%d new=%d" % (orig, len(s)))