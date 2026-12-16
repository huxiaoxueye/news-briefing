# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻晚报_2026-12-10.md"
s = io.open(p, encoding="utf-8").read()

old = "**商务部就美将涉华消极法案纳入2027财年国防授权法案答记者问：强烈不满、坚决反对**："
new = "**商务部就美将涉华消极法案纳入2027财年国防授权法案答问：强烈不满、坚决反对**："
assert old in s
s = s.replace(old, new, 1)

old2 = "发言人表示如美方一意孤行，必将坚决采取措施予以反制。"
new2 = "发言人表示如美方一意孤行，必将坚决反制。"
assert old2 in s
s = s.replace(old2, new2, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("已压11字")