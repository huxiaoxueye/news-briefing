# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻晚报_2026-12-11.md"
s = io.open(p, encoding="utf-8").read()

def rep(o, n):
    global s
    assert s.count(o) == 1, (s.count(o), o[:40])
    s = s.replace(o, n)

anchor = "（来源：[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-12/1225722929.PDF)｜发布：12月11日）\n"
add = anchor + """
- **美的集团121.06亿元回购注销完成，总股本由76.31亿股降至74.82亿股**：注销回购A股1.48亿股、占注销前总股本1.95%，中登深圳分公司12月10日办理完毕。回购均价81.52元/股，最高93.99元、最低73.66元。该方案原用于股权激励，4月29日董事会改为依法注销减少注册资本，6月5日股东会通过。真金白银减资在A股仍属少数，对每股收益有直接增厚。（来源：[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-12/1225721056.PDF)｜发布：12月11日）
"""
rep(anchor, add)

io.open(p, "w", encoding="utf-8").write(s)
print("done")