# -*- coding: utf-8 -*-
"""回溯 6l 命中的官方机构标注。

纠正两类问题：
  ① 官方内容却引媒体/转载站 → 改引官网原文
  ② 标注名把「内容主体」当成「出处」（如「商务部·新浪财经」）
     → 只标实际出处，不标内容主体

每条官方原文均经 WebSearch 找到并逐字核对数字。
"""
import re
import sys

EDITS = [
    # (文件, 旧链接片段, 新链接片段)
    ("05_归档/2026-11/新闻晚报_2026-11-19.md",
     "[中国人民银行公告·中新经纬](https://www.jwview.com/jingwei/kb/pc/11-19/240890.shtml)",
     "[中国人民银行](https://www.pbc.gov.cn/zhengcehuobisi/125207/125213/125431/"
     "125475/2026111908555223899/index.html)"),

    ("05_归档/2026-11/新闻晚报_2026-11-26.md",
     "[中国政府网·腾讯新闻](https://news.qq.com/rain/a/20261126A08T1000)",
     "[中国政府网](https://www.gov.cn/lianbo/202611/content_7087372.htm)"),

    ("05_归档/2026-11/新闻晚报_2026-11-26.md",
     "[工信部·中国经济网](https://www.ce.cn/xwzx/gnsz/gdxw/202611/"
     "t20261126_3307968.shtml)",
     "[工业和信息化部](https://www.miit.gov.cn/zwgk/zcwj/wjfb/tz/art/2026/"
     "art_808db1814bb74a0e87965d66e74f5b4b.html)"),

    ("05_归档/2026-11/新闻晚报_2026-11-26.md",
     "[商务部·腾讯新闻](https://news.qq.com/rain/a/20261126A0CMBQ00)",
     "[商务部](https://fdi.mofcom.gov.cn/come-datatongji-con.html?id=17059)"),

    # 标注名把内容主体当出处：只标实际出处
    ("05_归档/2026-11/新闻晚报_2026-11-26.md",
     "[商务部·新浪财经](https://finance.sina.com.cn/wm/2026-11-26/"
     "doc-inkaaiez1347776.shtml)",
     "[央广网](https://finance.cnr.cn/jjgd/20261126/t20261126_527884069.shtml)"),

    # 12-01 午报两处：同一份商务部公告 2026 年第 62 号
    # 11-30 晚报已引过官方链接 trb.mofcom.gov.cn，此处沿用同一原文
    ("05_归档/2026-12/新闻午报_2026-12-01.md",
     "[商务部公告](https://www.shanghaiinvest.com/cn/viewfile.php?id=22087)",
     "[商务部贸易救济调查局](https://trb.mofcom.gov.cn/myjjdc/art/2026/"
     "art_830c3917499a4c338ae335cc87784f2f.html)"),
]

ok = 0
for path, old, new in EDITS:
    txt = open(path, encoding="utf-8").read()
    n = txt.count(old)
    if n == 0:
        print("✗ 未找到：%s\n    %s" % (path, old[:70]))
        sys.exit(1)
    txt = txt.replace(old, new)
    open(path, "w", encoding="utf-8").write(txt)
    ok += n
    print("✓ %s  替换 %d 处" % (path.split("/")[-1], n))
    print("    %s" % old[:60])
    print("    → %s" % new[:60])

print()
print("共替换 %d 处" % ok)

# 复查：6l 应清零
sys.path.insert(0, ".")
import selfcheck as sc
import glob
import os

print()
print("=== 6l 复查 ===")
left = 0
for f in sorted(glob.glob("05_归档/2026-11/*.md")
                + glob.glob("05_归档/2026-12/*.md")):
    r = sc.check(f)
    for lv, cat, msg in r["issues"]:
        if "6l " in msg:
            left += 1
            print("  【%s】%s" % (os.path.basename(f), msg[:120]))
print("剩余 6l 命中：%d" % left)
