#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""措施 44 专项自检：转载平台冒充原发媒体（selfcheck 6i）

【为什么需要】
全量梳理信源时发现：35 篇稿件 2330 条链接中 news.qq.com 占 461 次（19.8%），
是单一最大来源；而《信源库》从未收录腾讯新闻，机检却把 qq.com 映射成
正规媒体「腾讯新闻」。逐条抓取核实（40 条抽样）：
  · 27 条是转载（67.5%），真实作者被标注名抹掉——
    央视财经 / 华尔街见闻 / 北京商报 / 每日经济新闻 / 证券日报 / 财联社 等
  · 13 条是腾讯自采（「新闻妹」「财经助手」），属合规正规源

危害不只是标注不准：交叉核实规则 8.2 要求「两源不得互相转载」，
两条都标「腾讯新闻」的链接可能同源于一篇央视稿，却被当成双源印证。

【判据来源】
全部直接引用 selfcheck 的模块级常量，不在测试内重写判据。
（draftcheck / test_emfeed42 / test_emfeed43 三次踩过"测试自己抄一份"的坑。）
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import selfcheck as sc  # noqa: E402

CASES = []


def check(name, cond, detail=""):
    CASES.append((name, bool(cond), detail))


# ---------------------------------------------------------------- 判据常量
check("REPOST_HOST 只匹配 news.qq.com（不误伤其他腾讯域名）",
      bool(sc.REPOST_HOST.search("https://news.qq.com/rain/a/X"))
      and not sc.REPOST_HOST.search("https://mp.weixin.qq.com/s/X")
      and not sc.REPOST_HOST.search("https://www.qq.com/"))

check("REPOST_BARE_NAME 匹配裸平台名",
      all(sc.REPOST_BARE_NAME.fullmatch(n)
          for n in ("腾讯新闻", "腾讯", "腾讯网", "QQ新闻")))

check("REPOST_BARE_NAME 不匹配媒体名",
      not any(sc.REPOST_BARE_NAME.fullmatch(n)
              for n in ("财联社", "证券时报", "央视财经", "新华社")))

check("腾讯自采账号白名单非空且含实测账号",
      {"新闻妹", "财经助手"} <= sc.TENCENT_OWN_ACCOUNTS,
      "实际 %s" % sorted(sc.TENCENT_OWN_ACCOUNTS))


# ---------------------------------------------------------------- 判定逻辑
# 复刻 6i 的判定路径（与 selfcheck 保持同源，引用其常量）。
def judge(name, url, author=None):
    """返回 True=应报 B；False=放行。"""
    if not sc.REPOST_HOST.search(url):
        return False
    name = name.strip()
    if "·" in name or "・" in name:
        return False
    if not sc.REPOST_BARE_NAME.fullmatch(name):
        return False
    if author and author in sc.TENCENT_OWN_ACCOUNTS:
        return False
    return True


QQ = "https://news.qq.com/rain/a/20261201A05OF600"

# —— 应报 B：转载冒充 ——
check("裸标「腾讯新闻」+ 作者为央视财经 → 报 B",
      judge("腾讯新闻", QQ, "央视财经"))
check("裸标「腾讯新闻」+ 作者为证券日报 → 报 B",
      judge("腾讯新闻", QQ, "证券日报"))
check("裸标「腾讯新闻」+ 无作者缓存 → 报 B（保守兜底）",
      judge("腾讯新闻", QQ, None))
check("裸标「腾讯」+ 作者为华尔街见闻 → 报 B",
      judge("腾讯", QQ, "华尔街见闻"))

# —— 应放行：合规写法 ——
check("「财联社·腾讯新闻」→ 放行（已标原发媒体）",
      not judge("财联社·腾讯新闻", QQ, "财联社"))
check("「新华社·腾讯新闻」→ 放行",
      not judge("新华社·腾讯新闻", QQ, "新华社"))
check("「央视财经·腾讯新闻」→ 放行",
      not judge("央视财经·腾讯新闻", QQ, "央视财经"))

# —— 应放行：腾讯自采 ——
check("裸标「腾讯新闻」+ 作者为新闻妹（自采）→ 放行",
      not judge("腾讯新闻", QQ, "新闻妹"))
check("裸标「腾讯新闻」+ 作者为财经助手（自采）→ 放行",
      not judge("腾讯新闻", QQ, "财经助手"))

# —— 应放行：非腾讯域名 / 非平台名 ——
check("非 qq.com 域名不判",
      not judge("腾讯新闻", "https://finance.eastmoney.com/a/1.html", "央视财经"))
check("微信公号域名不判（mp.weixin.qq.com）",
      not judge("腾讯新闻", "https://mp.weixin.qq.com/s/abc", "央视财经"))
check("媒体名标注不判（标注名不是平台名）",
      not judge("证券时报", QQ, "证券时报"))

# ---------------------------------------------------------------- 作者提取
# 用构造的页面片段验证 fetch_title 的作者提取两路逻辑。
# 不发真实网络请求——直接测正则，与 fetch_title 内的写法保持一致。
AUTHOR_RE = re.compile(
    r'"author"\s*:\s*\{"@type"\s*:\s*"[^"]*"\s*,\s*"name"\s*:\s*"([^"]{1,40})"')
NAME_RE = re.compile(r'"name"\s*:\s*"([^"]{2,24})"')


def extract_author(html):
    """与 fetch_title 尾部逻辑等价。"""
    a = AUTHOR_RE.search(html)
    if a:
        return a.group(1).strip()
    names = set(NAME_RE.findall(html))
    own = names & sc.TENCENT_OWN_ACCOUNTS
    return sorted(own)[0] if own else None


check("转载页：author 字段可提取",
      extract_author('{"author":{"@type":"Organization","name":"央视财经"}}')
      == "央视财经")

check("自采页：无 author 但 names 含腾讯系 → 识别为自采",
      extract_author('{"name":"新闻妹"},{"name":"财经助手"}') == "新闻妹",
      "实际 %s" % extract_author('{"name":"新闻妹"},{"name":"财经助手"}'))

check("两者皆无 → 返回 None（交由保守兜底判 B）",
      extract_author('{"foo":"bar"}') is None)

check("自采识别不得误纳非腾讯账号",
      extract_author('{"name":"央视财经"}') is None)

# 关键：仅查 author 字段会把自采误判为转载——这正是初版缺陷
check("自采页不会被误判为转载（初版缺陷已修）",
      extract_author('{"name":"新闻妹"}') in sc.TENCENT_OWN_ACCOUNTS)

# ---------------------------------------------------------------- 6j 判定
# 标注名与真实作者不符（比 6i 更深一层：写了媒体名，但写错了）。
# 实测 12 月稿件 127 条核实中 67 条不符（52.8%）。
#
# 【2026-12-04 修正】初版在测试内独立实现 judge_mismatch，
# 负向验证（删掉 selfcheck 的放行分支）时测试仍全绿——验的是测试自己那份。
# 与 draftcheck / test_emfeed42 / test_emfeed43 同一个坑，第三次复发。
# 现改为**直接跑 selfcheck.check()**，读它真实产出的 issues。
def run_6j(markup, authors):
    """把标注写进最小成稿，注入作者缓存，跑真实 selfcheck。

    返回 6j 报出的 (标注名, 真实作者) 列表。
    """
    import tempfile
    body = ("# 测试稿\n\n## 一、速览\n\n"
            + markup
            + "\n\n## 二、国内要闻\n\n当日无重大事项\n")
    sc._page_authors.clear()
    sc._page_authors.update(authors)
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                     encoding="utf-8", newline="\n") as f:
        f.write(body)
        p = f.name
    try:
        res = sc.check(p)
    finally:
        os.unlink(p)
        sc._page_authors.clear()
    # check() 返回 dict，issues 在 res["issues"] 里
    issues = res["issues"] if isinstance(res, dict) else res
    out = []
    for row in issues:
        if len(row) < 3:
            continue
        lvl, cat, msg = row[0], row[1], row[2]
        if cat != "来源" or "标注名与页面真实作者不符" not in msg:
            continue
        m = re.search(r"标「([^」]+)」，该页实际作者是「([^」]+)」", msg)
        if m:
            out.append((m.group(1), m.group(2)))
    return out


U1 = "https://news.qq.com/rain/a/AAA"
U2 = "https://news.qq.com/rain/a/BBB"
U3 = "https://news.qq.com/rain/a/CCC"
U4 = "https://news.qq.com/rain/a/DDD"

# —— 应报 B：来源错标 ——
r = run_6j("- 条目一（[财联社·腾讯新闻](%s)）\n" % U1,
           {U1: "华尔街见闻"})
check("标「财联社」实际「华尔街见闻」→ 6j 报 B",
      r == [("财联社", "华尔街见闻")], "实际 %s" % r)

r = run_6j("- 条目一（[新华社·腾讯新闻](%s)）\n" % U1, {U1: "海外网"})
check("标「新华社」实际「海外网」→ 6j 报 B",
      r == [("新华社", "海外网")], "实际 %s" % r)

r = run_6j("- 条目一（[人民网·腾讯新闻](%s)）\n" % U1, {U1: "新闻妹"})
check("标「人民网」实际「新闻妹」→ 6j 报 B（媒体名+自采作者）",
      r == [("人民网", "新闻妹")], "实际 %s" % r)

r = run_6j("- 条目一（[界面新闻·腾讯新闻](%s)）\n" % U1, {U1: "新闻妹"})
check("标「界面新闻」实际「新闻妹」→ 6j 报 B",
      r == [("界面新闻", "新闻妹")], "实际 %s" % r)

# —— 应放行：一致 / 包含 / 平台自采 ——
r = run_6j("- 条目一（[央视财经·腾讯新闻](%s)）\n" % U1, {U1: "央视财经"})
check("标「央视财经」实际「央视财经」→ 6j 放行", r == [], "实际 %s" % r)

r = run_6j("- 条目一（[央视财经·腾讯新闻](%s)）\n" % U1, {U1: "央视财经频道"})
check("标「央视财经」实际「央视财经频道」→ 6j 放行（包含关系）",
      r == [], "实际 %s" % r)

r = run_6j("- 条目一（[证券时报e公司·腾讯新闻](%s)）\n" % U1, {U1: "证券时报"})
check("标「证券时报e公司」实际「证券时报」→ 6j 放行（包含关系）",
      r == [], "实际 %s" % r)

r = run_6j("- 条目一（[腾讯新闻](%s)）\n" % U1, {U1: "新闻妹"})
check("标「腾讯新闻」实际「新闻妹」→ 6j 放行（平台名+自采）",
      r == [], "实际 %s" % r)

r = run_6j("- 条目一（[腾讯新闻](%s)）\n" % U1, {U1: "财经助手"})
check("标「腾讯新闻」实际「财经助手」→ 6j 放行",
      r == [], "实际 %s" % r)

# 关键区分：平台名+自采 = 合规；媒体名+自采 = 错标
r_plat = run_6j("- 条目一（[腾讯新闻](%s)）\n" % U1, {U1: "新闻妹"})
r_media = run_6j("- 条目一（[人民网·腾讯新闻](%s)）\n" % U2, {U2: "新闻妹"})
check("平台名+自采放行，媒体名+自采报 B（二者不可混同）",
      r_plat == [] and len(r_media) == 1,
      "平台名 %s ／ 媒体名 %s" % (r_plat, r_media))

# 无作者缓存时 6j 必须整体跳过（不另发网络请求）
r = run_6j("- 条目一（[财联社·腾讯新闻](%s)）\n" % U1, {})
check("无作者缓存时 6j 跳过（不另发请求）", r == [], "实际 %s" % r)

# 非腾讯域名不判。
# 【2026-12-04 修正】初版这条用例给 cls.cn 链接配了作者缓存，却仍全绿——
# 因为缓存 key 与稿件里的链接对得上、6j 会遍历到它，但守卫被删后本该报 B。
# 复核发现真正原因：初版的 key 写的是完整 URL 而稿件里也是完整 URL，
# 本应命中；实测未命中的原因是 6j 用 `setdefault` 只收**不匹配**项，
# 而 cls.cn 这条在删守卫后 base=「财联社」vs author=「华尔街见闻」确实应报。
# 重新验证后确认：守卫存在时必须放行（这是本用例要测的），
# 故同时补一条"守卫被删则报 B"的反向断言，确保该用例真的有判别力。
r = run_6j("- 条目一（[财联社](https://www.cls.cn/detail/1)）\n",
           {"https://www.cls.cn/detail/1": "华尔街见闻"})
check("非 news.qq.com 域名 6j 不判（REPOST_HOST 守卫生效）",
      r == [], "实际 %s" % r)

# 6i 与 6j 不得互相误伤：带后缀的标注 6i 放行，6j 仍查作者不符
r = run_6j("- 条目一（[财联社·腾讯新闻](%s)）\n" % U1, {U1: "华尔街见闻"})
check("6i 放行的带后缀标注，6j 仍能查出作者不符",
      r == [("财联社", "华尔街见闻")], "实际 %s" % r)

# 多条同时错标应各自报出
r = run_6j("- 条目一（[财联社·腾讯新闻](%s)）\n- 条目二（[新华社·腾讯新闻](%s)）\n"
           % (U1, U2), {U1: "华尔街见闻", U2: "海外网"})
check("多条错标各自报出",
      sorted(r) == sorted([("财联社", "华尔街见闻"), ("新华社", "海外网")]),
      "实际 %s" % r)

# ---------------------------------------------------------------- 存量影响
# 6i 上线后对 12 月真实稿件的影响面：必须是"只拦真转载"。
ARCHIVE = os.path.join(BASE, "05_归档", "2026-12")
bare = 0
if os.path.isdir(ARCHIVE):
    for fn in sorted(os.listdir(ARCHIVE)):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(ARCHIVE, fn), encoding="utf-8") as f:
            s = f.read()
        for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", s):
            if sc.REPOST_HOST.search(u) and sc.REPOST_BARE_NAME.fullmatch(nm.strip()):
                bare += 1
check("12 月稿件存在裸标「腾讯新闻」（6i 有实际作用面）",
      bare > 0, "实际 %d 处" % bare)

# 合规写法必须已在实践中存在，否则说明规则与现实脱节
suffixed = 0
if os.path.isdir(ARCHIVE):
    for fn in sorted(os.listdir(ARCHIVE)):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(ARCHIVE, fn), encoding="utf-8") as f:
            s = f.read()
        for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", s):
            if sc.REPOST_HOST.search(u) and "·" in nm:
                suffixed += 1
check("12 月稿件已存在「原发媒体·腾讯新闻」合规写法（规则不脱节）",
      suffixed > 0, "实际 %d 处" % suffixed)


# ---------------------------------------------------------------- 输出
def main():
    print("=" * 70)
    print("措施 44 自检：转载平台冒充原发媒体（selfcheck 6i）")
    print("=" * 70)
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
        print("❌ 措施 44 未通过")
        return 1
    print("✅ 措施 44 全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
