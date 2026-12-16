#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""措施 46 专项自检：微信推送版式 + 在线文章页阅读体验

【为什么需要】
12-04 之前，推送文案是「三行字 + 一个裸网址」，文章页只有浅色一种配色、
字号不可调、十节目录被删、来源是一行灰字、表格表头被整行丢弃、文末
「**声明**：…」被当成第十节正文渲染。读者反馈集中在两处：夜里读刺眼、
长文跳节困难、来源链接点不中。

【判据来源】
全部直接调用生产代码（render_article / push_card / selfcheck）并检查其
**真实输出**，不在测试内复制判据。
（draftcheck / test_emfeed42 / test_emfeed43 三次踩过"测试自己抄一份"的坑。）

【负向验证】
两项：给页面 h2 加属性、删掉一个 item，都必须让 selfcheck 7b 真的报出差异。
用 sc.BASE 指向临时目录注入，不碰生产文件。
"""
import os
import re
import shutil
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import render_article as ra          # noqa: E402
import push_card as pc               # noqa: E402
import selfcheck as sc               # noqa: E402

CASES = []


def check(name, cond, detail=""):
    CASES.append((name, bool(cond), detail))


NOON = os.path.join(BASE, "05_归档", "2026-12", "新闻午报_2026-12-04.md")
TAB = os.path.join(BASE, "05_归档", "2026-11", "新闻午报_2026-11-24.md")

md = open(NOON, encoding="utf-8").read()
page = ra.convert(md)
h1, sections, _notice = ra.parse_sections(md)

# ---------------------------------------------------------------- 结构硬约束
check("页面无残留占位符", not re.findall(r"\{\{[a-zA-Z_]+\}\}", page),
      str(re.findall(r"\{\{[a-zA-Z_]+\}\}", page)[:5]))
# 【2026-12-04 真实事故】模板从 str.format 改成占位符替换后，CSS 里的双花括号
# 变成字面量，整段样式被打断——统计胶囊、编号徽标、来源胶囊全部失效，
# 而"无残留占位符"那一项因为正则只认小写占位符，**没抓住**。
# 现在直接检查 <style> 块内不得有成对双括号，并逐条确认关键选择器是单括号形态。
# （JS 里的 `}}` 是合法的嵌套闭合，不在此列。）
_styles = re.findall(r"<style>(.*?)</style>", page, re.S)
check("CSS 无字面双花括号（曾导致整段样式失效）",
      _styles and all("{{" not in s and "}}" not in s for s in _styles),
      "style 块数 %d" % len(_styles))
check("关键选择器均为单括号形态",
      all(sel in _styles[0] for sel in
          ('.pill{', '.chip{', '.num{', 'h2::before{', '.topbar{', '.drawer{',
           'html[data-theme="dark"]{', '@media (prefers-color-scheme:dark){')),
      "缺失：%s" % [sel for sel in ('.pill{', '.chip{', '.num{', 'h2::before{',
                                    '.topbar{', '.drawer{', 'html[data-theme="dark"]{')
                    if _styles and sel not in _styles[0]])
check("h2 均为纯文本无属性（7b 靠 <h2>(.*?)</h2> 分节）",
      len(re.findall(r"<h2>", page)) == len(sections)
      and not re.findall(r"<h2 [^>]*>", page))
check("条目数与成稿一致（<div class=\"item\"> 无属性）",
      page.count('<div class="item">') == ra.count_items(sections) == 56,
      "页面 %d／成稿 %d" % (page.count('<div class="item">'), ra.count_items(sections)))
check("十节齐全", len(re.findall(r"<h2>", page)) == 10)
check("header 保留 data-headline / data-count / data-stats",
      all(k in page for k in ('data-headline="', 'data-count="', 'data-stats="')))
check("<title> 仍是标题四要素（目录页靠它取刊名/日期/星期）",
      "<title>新闻午报" in page and "农历" in page)

# ---------------------------------------------------------------- 阅读体验
check("深浅双主题：手动切换 + 跟随系统",
      'html[data-theme="dark"]' in page and "prefers-color-scheme:dark" in page)
check("字号可调且记忆（--fs 变量 + localStorage）",
      "--fs:" in page and "wb_brief_fs" in page and "wb_brief_theme" in page)
check("阅读辅助元件齐全（进度条/吸顶栏/抽屉目录/回顶/提示）",
      all(i in page for i in ('id="pbar"', 'id="topbar"', 'id="drawer"',
                              'id="fab"', 'id="toast"', 'id="btnToc"')))
check("抽屉目录列出全部十节",
      page.count('class="dr-n"') == 10)
check("来源行三段式：来源 + 胶囊链接 + 时间",
      'class="chip"' in page and 'class="src-t"' in page and 'class="src-k"' in page)
check("来源胶囊带可点 href 且新窗口打开",
      len(re.findall(r'<a class="chip" href="https?://[^"]+" target="_blank"', page)) > 40)
check("刊头统计条：条数 / 节数 / 阅读时长",
      re.search(r'class="pill">本期 56 条<', page)
      and re.search(r'class="pill">10 节<', page)
      and "分钟读完" in page)
check("页脚有往期入口与回顶",
      'href="index.html"' in page and 'id="totop"' in page)

# ---------------------------------------------------------------- 文末声明
check("文末「**声明**：…」进页脚且只出现一次",
      page.count("严格执行午报时间窗口") == 1 and "disclaimer" in page)
decl = ra.tail_declaration(md)
check("tail_declaration 取到真实声明正文", bool(decl) and "本简报" in decl)
md_italic = ("# 新闻早报　2026年12月4日　星期五　农历十月廿六\n\n"
             "## 一、早报速览\n\n- **甲**：乙。（来源：[丙](https://a.cn)｜12月4日）\n\n"
             "---\n\n*本期严格执行早报时间窗口。本简报仅供参考，不构成投资建议。*\n")
check("斜体写法同样取得到声明",
      (ra.tail_declaration(md_italic) or "").find("严格执行早报时间窗口") >= 0)
check("声明被摘出正文，不算进最后一节",
      "严格执行午报时间窗口" not in ra.strip_tail(md))

# ---------------------------------------------------------------- 表格
tab_md = open(TAB, encoding="utf-8").read()
tab_page = ra.convert(tab_md)
check("行情表独立成块（不再被上一条新闻吞掉）",
      '<div class="tbl has-head"' in tab_page)
check("表头保留：tbl-head + 每行 tbl-k 标签",
      'class="tbl-head"' in tab_page and 'class="tbl-k"' in tab_page)
check("表格单元格按红涨绿跌着色（+0.47% 为涨）",
      '<span class="up">+0.47%</span>' in tab_page)
check("表格不计入条目数（对账口径不变）",
      tab_page.count('<div class="item">') == ra.count_items(ra.parse_sections(tab_md)[1]))

# ---------------------------------------------------------------- 推送文案
URL = "https://daily-brief-82994.app.workbuddy.host/noon-2026-12-04.html?sharecode=73E3HRO2QN"
msg = pc.build_message(md, URL)
text = msg["text"]
lines = text.split("\n")

check("首行含刊名 + 日期 + 星期 + 档位", lines[0].startswith("新闻午报｜12月4日 星期五"))
check("【头条】单独成行", any(l.startswith("【头条】") for l in lines))
check("速览编号列出且从 1 开始", "▍本期速览" in text and re.search(r"^1\. ", text, re.M))
check("速览条数不超过 DESC_MAX", len(re.findall(r"^\d+\. ", text, re.M)) <= pc.DESC_MAX)
check("统计行含条数 / 十节 / 阅读时长",
      re.search(r"本期 56 条 · 十节 · 约 \d+ 分钟读完", text) is not None)
check("链接独立成行且前有引导语",
      lines[-1] == URL and "点击下方链接" in lines[-2])
check("推送条数与页面 data-count 同源一致",
      str(msg["count"]) == re.search(r'data-count="(\d+)"', page).group(1))
check("推送阅读时长与页面一致",
      msg["minutes"] == int(re.search(r"约 (\d+) 分钟读完", page).group(1)))
check("推送文案远低于微信单条上限", len(text) < 2048, "%d 字符" % len(text))
check("单条速览超长被截断", all(len(l) <= pc.HEAD_MAX + 4
                            for l in lines if re.match(r"^\d+\. ", l)))

plain_msg = pc.build_message(md, URL, plain=True)
check("--plain 退回极简版式仍可用",
      plain_msg["text"].startswith("【新闻午报】") and plain_msg["text"].split("\n")[-1] == URL)
check("with_share 对已带 sharecode 的链接不再追加",
      pc.with_share(URL) == URL)

# 口径联动：真删掉一整条，条数必须正好少 1（证明是真算出来的，不是写死的）。
# 不允许用 or 兜底——兜底等于这项永远通过，等于没测。
_item_lines = [ln for ln in md.split("\n") if ln.startswith("- **")]
md2 = md.replace(_item_lines[-1], "", 1)
check("删掉一条后推送条数正好少 1（口径真实生效）",
      pc.build_message(md2, URL)["count"] == msg["count"] - 1,
      "改后 %d／原 %d" % (pc.build_message(md2, URL)["count"], msg["count"]))
check("删掉一条后页面 data-count 同步少 1",
      re.search(r'data-count="(\d+)"', ra.convert(md2)).group(1) == str(msg["count"] - 1))

# ---------------------------------------------------------------- 目录页
entries = ra.scan_entries(os.path.join(BASE, "06_文章页"))
idx = ra.build_index(os.path.join(BASE, "06_文章页"), entries)
check("目录页支持刊别筛选与搜索",
      'data-kind=' in idx and 'id="q"' in idx and 'class="tab' in idx)
check("目录页深浅主题与文章页一致",
      'html[data-theme="dark"]' in idx and "wb_brief_theme" in idx)
check("目录页能读出每期条数", any(e.get("count") for e in entries))
check("目录页无残留占位符", not re.findall(r"\{\{[a-zA-Z_]+\}\}", idx))
_idx_styles = re.findall(r"<style>(.*?)</style>", idx, re.S)
check("目录页 CSS 无字面双花括号",
      _idx_styles and all("{{" not in s and "}}" not in s for s in _idx_styles))

# ---------------------------------------------------------------- 7b 真实对账
rows = sc.sync_check("2026-12-04")
bad = [r for r in rows if r["稿"] != r["页"]]
check("7b 对账：12-04 成稿与页面条目一致", rows and not bad,
      str([(r["刊"], r["稿"], r["页"]) for r in rows]))

# ---------------------------------------------------------------- 负向验证
tmp = tempfile.mkdtemp(prefix="fmt46_")
try:
    os.makedirs(os.path.join(tmp, "05_归档", "2026-12"))
    os.makedirs(os.path.join(tmp, "06_文章页"))
    shutil.copy(NOON, os.path.join(tmp, "05_归档", "2026-12", "新闻午报_2026-12-04.md"))
    good = os.path.join(tmp, "06_文章页", "noon-2026-12-04.html")

    with open(good, "w", encoding="utf-8") as f:
        f.write(page)
    old_base = sc.BASE
    sc.BASE = tmp
    check("负向基线：未改动的页面 7b 不报错",
          not [r for r in sc.sync_check("2026-12-04") if r["稿"] != r["页"]])

    with open(good, "w", encoding="utf-8") as f:
        f.write(page.replace("<h2>", '<h2 id="x">', 1))
    neg1 = [r for r in sc.sync_check("2026-12-04") if r["稿"] != r["页"]]
    check("负向①：h2 加属性后 7b 必须报差异", bool(neg1))

    with open(good, "w", encoding="utf-8") as f:
        f.write(page.replace('<div class="item">', "", 1))
    neg2 = [r for r in sc.sync_check("2026-12-04") if r["稿"] != r["页"]]
    check("负向②：少一条 item 后 7b 必须报差异", bool(neg2))
    sc.BASE = old_base
finally:
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    bad = 0
    for name, ok, detail in CASES:
        if ok:
            print("  ✅ %s" % name)
        else:
            bad += 1
            print("  ✗  %s" % name)
            if detail:
                print("      %s" % detail)
    n = len(CASES)
    print("-" * 70)
    print("共 %d 项：通过 %d，失败 %d" % (n, n - bad, bad))
    if bad:
        print("❌ 措施 46 未通过")
        return 1
    print("✅ 措施 46 全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
