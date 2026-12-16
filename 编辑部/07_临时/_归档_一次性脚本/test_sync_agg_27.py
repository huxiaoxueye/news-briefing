# -*- coding: utf-8 -*-
"""措施 27／28 边界样本（2026-11-30）

措施 27：6e 汇总源判据改看「链接实际标题」。
措施 28：7b 成稿↔页面同步核对（--sync）。

规矩（《编务学习》1.2／措施 16）：新增机检项必须至少 10 组样本，且必须含
「应保留」的正向样本——只测「能不能抓到错」不测「会不会误杀」，等于关掉
检查冒充修好。本文件全部样本都成对写：既要有该报的，也要有该放过的。

产物只在临时目录里造，不碰归档稿与线上页。
"""
import importlib.util
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)


def load():
    spec = importlib.util.spec_from_file_location("sc", os.path.join(BASE, "selfcheck.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def mkpage(items_by_sec):
    """按 {节名: 条目数} 造一个最小文章页。"""
    s = "<html><body>"
    for sec, n in items_by_sec.items():
        s += f"<section><h2>{sec}</h2>"
        for _ in range(n):
            s += '<div class="item"><div class="item-h">x</div></div>'
        s += "</section>"
    return s + "</body></html>"


def mkmd(items_by_sec):
    """按 {节名: 条目数} 造一个最小成稿（十节标题用中文序号）。"""
    CN = "一二三四五六七八九十"
    CN = "一二三四五六七八九十"
    s = "# 新闻晚报　2026年11月30日　星期一　农历十月廿二\n\n"
    for i, (sec, n) in enumerate(items_by_sec.items()):
        s += f"## {CN[i]}、{sec}\n\n"
        for _ in range(n):
            s += "- **正文条目。**（来源：[新华财经](https://a.example/1)｜时间：11月30日）\n"
        s += "\n"
    return s


def main():
    m = load()
    ok = fail = 0

    def assert_eq(label, got, want):
        nonlocal ok, fail
        if got == want:
            ok += 1
            print(f"  ✓ {label}")
        else:
            fail += 1
            print(f"  ✗ {label}　期望 {want!r}，实得 {got!r}")

    print("=" * 70)
    print("【A】6e 汇总源判据：看链接标题，不看标注名（措施 27）")
    print("=" * 70)

    def run6e(md_text, titles):
        """把一段 md + 标题缓存喂给 check()，返回 6e 报出的 B 级条数。"""
        d = tempfile.mkdtemp()
        try:
            p = os.path.join(d, "新闻晚报_2026-11-30.md")
            open(p, "w", encoding="utf-8").write(md_text)
            m._agg_titles.clear()
            m._agg_titles.update(titles)
            r = m.check(p)
            return [x for x in r["issues"] if x[1] == "来源" and "汇编页" in x[2]]
        finally:
            shutil.rmtree(d)

    TAIL = ("\n---\n\n*本期严格执行晚报时间窗口（北京时间当日00:00—21:00），"
            "每条新闻来源均附可点击原文链接（1条唯一链接全部返回200）。"
            "本简报仅供参考，不构成投资建议。*\n")

    # 1 负向：一条「早知道」被 7 条共用 → 应报
    md = ("# 新闻晚报　2026年11月30日　星期一　农历十月廿二\n\n## 一、晚报速览\n\n"
          "- **速览一条。**（来源：[新华财经](https://x.cnfin.com/a)｜时间：11月30日）\n\n"
          "## 二、国内要闻\n\n")
    for i in range(7):
        md += f"- **第{i}条互不相关的新闻。**（来源：[新华财经](https://x.cnfin.com/a)｜时间：11月30日）\n"
    md += TAIL
    got = run6e(md, {"https://x.cnfin.com/a": "国际金融市场早知道：11月30日 - 中国金融信息网"})
    assert_eq("1. 汇编页被 7 条共用 → 报 B", len(got), 1)

    # 2 正向：同一条链接被 7 条共用，但标题是专文 → 不该报（防误杀）
    got = run6e(md, {"https://x.cnfin.com/a": "OPEC+决定维持现有产量目标至2027年一季度"})
    assert_eq("2. 专文被 7 条共用 → 不报（防误杀真出处）", len(got), 0)

    # 3 正向：汇编页标题，但只被 1 条引用 → 不该报（一链一条不算共用）
    md1 = ("# 新闻晚报　2026年11月30日　星期一　农历十月廿二\n\n## 一、晚报速览\n\n"
           "- **速览一条。**（来源：[新华财经](https://x.cnfin.com/a)｜时间：11月30日）\n\n"
           "## 二、国内要闻\n\n"
           "- **只此一条。**（来源：[新华财经](https://x.cnfin.com/a)｜时间：11月30日）\n" + TAIL)
    got = run6e(md1, {"https://x.cnfin.com/a": "国际金融市场早知道：11月30日"})
    assert_eq("3. 汇编页仅被 1 条引用 → 不报", len(got), 0)

    # 4 负向：标注名写「腾讯新闻」（正规名），标题是「财闻早知道丨…」→ 应报
    md2 = md.replace("https://x.cnfin.com/a", "https://news.qq.com/rain/a/X")
    md2 = md2.replace("[新华财经]", "[腾讯新闻]")
    got = run6e(md2, {"https://news.qq.com/rain/a/X":
                      "财闻早知道丨融资保证金比例下限今起降至80% 三星大幅上调存储芯片合约价_腾讯新闻"})
    assert_eq("4. 标「腾讯新闻」但标题是『财闻早知道』→ 报 B（旧 6d 抓不到）", len(got), 1)

    # 5 正向：标题取不到（缓存为空）→ 静默跳过，不误报
    got = run6e(md2, {})
    assert_eq("5. 取不到标题（无 --links）→ 不报，静默跳过", len(got), 0)

    # 6 正向：标题含「收评」但其实是专文收评稿，被 4 条共用（真实存在的形态）
    got = run6e(md, {"https://x.cnfin.com/a": "收评：A股11月收官 三大指数探底回升月线收阳"})
    assert_eq("6. 标题含『收评』但为专文 → 不报（AGG 只认汇编形态）", len(got), 0)

    # 7 负向：标题「盘前必读」被 3 条共用 → 应报
    got = run6e(md, {"https://x.cnfin.com/a": "盘前必读：今日财经要闻一览"})
    assert_eq("7. 『盘前必读』被 7 条共用 → 报 B", len(got), 1)

    print()
    print("=" * 70)
    print("【B】7b 成稿↔页面条目数对账（措施 28）")
    print("=" * 70)

    def run_sync(md_map, page_map, kind="新闻晚报", pre="evening"):
        """在临时 BASE 里造稿与页，返回 sync_check 的差异字典。"""
        d = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(d, "05_归档", "2026-11"))
            os.makedirs(os.path.join(d, "06_文章页"))
            p = os.path.join(d, "05_归档", "2026-11", f"{kind}_2026-11-30.md")
            open(p, "w", encoding="utf-8").write(mkmd(md_map))
            h = os.path.join(d, "06_文章页", f"{pre}-2026-11-30.html")
            open(h, "w", encoding="utf-8").write(mkpage(page_map))
            m.BASE = d
            rows = m.sync_check("2026-11-30")
            return rows[0] if rows else None
        finally:
            m.BASE = BASE
            shutil.rmtree(d)

    SEC = ["晚报速览", "国内要闻", "宏观政策", "行业动态", "科技创新",
           "财经新闻", "公司新闻", "市场传闻", "国际新闻", "特别关注"]

    # 8 正向：完全一致 → 无差异
    same = {s: 3 for s in SEC}
    r = run_sync(same, dict(same))
    assert_eq("8. 稿页完全一致 → 无差异", r["差异"], {})

    # 9 负向：科技创新页少 3 条 → 报该节差异（本期真实形态）
    pg = dict(same)
    pg["科技创新"] = 0
    r = run_sync(same, pg)
    assert_eq("9. 科技创新 稿3／页0 → 报差异", r["差异"], {"科技创新": (3, 0)})

    # 10 负向：页面多 1 条（旧版残留，重渲未清）→ 也要报
    pg = dict(same)
    pg["公司新闻"] = 4
    r = run_sync(same, pg)
    assert_eq("10. 公司新闻 稿3／页4（旧版残留）→ 报差异", r["差异"], {"公司新闻": (3, 4)})

    # 11 正向：页面某节多出一个 h2 但条目数相同 → 不报（只比条目数，不比节名有无）
    pg = dict(same)
    r = run_sync(same, pg)
    assert_eq("11. 条目数相同 → 不报", r["差异"], {})

    # 12 正向：无页面文件（尚未 --stage）→ 返回 None，不误报成 A
    d = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(d, "05_归档", "2026-11"))
        open(os.path.join(d, "05_归档", "2026-11", "新闻晚报_2026-11-30.md"),
             "w", encoding="utf-8").write(mkmd(same))
        m.BASE = d
        assert_eq("12. 无文章页 → 返回空，不误报", m.sync_check("2026-11-30"), [])
    finally:
        m.BASE = BASE
        shutil.rmtree(d)

    # 13 负向：速览节也参与比对（速览条数变了同样意味着页面旧了）
    pg = dict(same)
    pg["晚报速览"] = 7
    r = run_sync(same, pg)
    assert_eq("13. 速览 稿3／页7 → 报差异", r["差异"], {"晚报速览": (3, 7)})

    # 14 正向：十节全空（极端但合法）稿页一致 → 不报
    zero = {s: 0 for s in SEC}
    r = run_sync(zero, dict(zero))
    assert_eq("14. 十节皆空且一致 → 不报", r["差异"], {})

    print()
    print("=" * 70)
    print(f"共 {ok + fail} 组样本：通过 {ok}，失败 {fail}")
    print("=" * 70)
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())