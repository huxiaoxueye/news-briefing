# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻午报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

old = "- **天润工业拟收购境外公司股权及境内资产，同日发布更正公告**：公司披露《关于拟收购境外公司股权及境内资产的公告（更正后）》并同步发布更正公告，具体标的与对价以更正后文本为准。（来源：[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-07/1225710440.PDF)｜12月7日）"
new = "- **天润工业拟收购德国HOERBIGER旗下燃气发动机喷射器及阀门业务**：公司拟以自有或自筹资金收购HOERBIGER Holding AG该块业务，含境外公司股权及境内资产（NOVA项目），标的运营币种主要为欧元。交易尚需国内外主管机构审批并完成交割先决条件，存在无法交割风险；完成后将确认一定金额商誉。（来源：[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-07/1225710440.PDF)｜12月7日）"

if old not in s:
    print("MISS")
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")