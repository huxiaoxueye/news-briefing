# -*- coding: utf-8 -*-
"""措施 49 边界样本：指标表「缺行」检测

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测函数：selfcheck.check_missing_rows() -> (now_miss, old_miss)

背景（2026-12-04）：
    `check_on_time_ledger()` 遍历卡里**已经有的行**去比日志。卡里 12-04
    只有晚报一行，早报（含补编）与午报整行缺失——`--ontime` 仍输出
    「共 3 处不一致」，三处全是 11 月历史项，对当日缺的两行一字不提。
    **检查范围不在检查范围内，「没记」与「没问题」在输出上完全同形。**
    12-01 已缺过午报一行，靠人眼补上；同一形态四天内从缺一行长到缺两行。

分组：
  A 当日实况（必须抓到）——本条要防的就是它
  B 正向样本：行齐全不许报（防误杀）
  C 补编行抵扣：补编行与主行共用 (日期,刊别)，应算已覆盖
  D 建卡日分界：早于 2026-12-01 归历史，不计入失败
  E 脏输入不得崩
  F 真实仓库回放

运行：python tests/test_missing49.py
"""
import os
import re
import sys
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import selfcheck as sc  # noqa: E402

HDR = "## 一、本期三个观察指标（每期更新首行）\n\n| 期次 | 准时发布率 | 复盘留痕率 | A 级差错 |\n|---|---|---|---|\n"


def build(tmp, log_lines, card_rows, card_name="日复盘卡_2026-12.md"):
    """在临时目录搭一个最小仓库：publish_timing.log + 一张复盘卡。"""
    t = os.path.join(tmp, "07_临时")
    os.makedirs(t, exist_ok=True)
    # 【措施 53】空归档必须显式造出来。
    # 新口径「有归档成稿也算应记」会去 tmp/05_归档 找稿；若该目录不存在，
    # find_paper 会按 daybrief.ARCHIVE（真实仓库）去找，读到 12-04 的真稿，
    # 于是每组样本都被真实数据污染、全部报缺三刊。
    # 空目录即可隔断——这跟 12-05 那次「卡片缺后续 ## 节」是同一类错误：
    # 脚手架只桩了一半环境，失败却看着像被测函数坏了。
    os.makedirs(os.path.join(tmp, "05_归档", "2026-12"), exist_ok=True)
    with open(os.path.join(t, "publish_timing.log"), "w", encoding="utf-8") as f:
        for ln in log_lines:
            f.write(ln + "\n")
    if card_rows is not None:
        # 必须带后续 `## ` 节：被测函数用 lookahead 划定「一、」节的边界，
        # 没有下一节时整节读不到、卡片等于不存在（本脚本首版即栽在这里，
        # 11 组「正向」全部失败，看起来像被测函数坏了）。
        body = (HDR + "".join(r + "\n" for r in card_rows)
                + "\n---\n\n## 二、三问记录\n\n| 日期 | 刊次 |\n|---|---|\n")
        with open(os.path.join(t, card_name), "w", encoding="utf-8") as f:
            f.write(body)
    return t


def fin(day, kind, hhmm="21:00:19"):
    return f"2026-12-04 {hhmm}\t新闻{kind}_{day}.md\tfinish\t3.2s\thttps://x/y.html"


def row(day, kind, claim="1/1"):
    return f"| {day} {kind} | **{claim}** | 1/1 | 0／0（机检 A0） |"


def run(name, log_lines, card_rows, want_now, want_old, note, tmp, old_base=None):
    """执行一组样本并打印结果。返回 True/False。"""
    for fn in os.listdir(tmp):
        p = os.path.join(tmp, fn)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    build(tmp, log_lines, card_rows)
    orig = sc.BASE
    sc.BASE = tmp
    try:
        now, old = sc.check_missing_rows()
    finally:
        sc.BASE = orig
    now2 = sorted([tuple(x) for x in now])
    old2 = sorted([tuple(x) for x in old])
    ok = now2 == sorted(want_now) and old2 == sorted(want_old)
    print(f"  {'✅' if ok else '❌'} {name}｜{note}")
    if not ok:
        print(f"      期望 now={sorted(want_now)} old={sorted(want_old)}")
        print(f"      实得 now={now2} old={old2}")
    return ok


def main():
    tmp = tempfile.mkdtemp(prefix="m49_")
    res = []
    try:
        # ---- A 当日实况 ----
        res.append(run(
            "01", [fin("2026-12-04", "早报", "08:48:33"), fin("2026-12-04", "午报", "12:30:06"),
                   fin("2026-12-04", "晚报")],
            [row("2026-12-04", "晚报")],
            [("2026-12-04", "早报"), ("2026-12-04", "午报")], [],
            "12-04 实况：卡里只有晚报一行，早报/午报整行缺失——本条要防的就是它", tmp))

        res.append(run(
            "02", [fin("2026-12-01", "午报", "12:30:09")],
            [row("2026-12-01", "早报")],
            [("2026-12-01", "午报")], [],
            "12-01 同型第一例：只缺午报一行，当时靠人眼补上", tmp))

        res.append(run(
            "03", [fin("2026-12-04", "早报"), fin("2026-12-04", "午报"), fin("2026-12-04", "晚报")],
            [row("2026-12-04", "晚报")],
            [("2026-12-04", "早报"), ("2026-12-04", "午报")], [],
            "缺两期须两期都报，不许只报第一个就返回", tmp))

        # ---- B 正向样本：齐全不许报 ----
        res.append(run(
            "04", [fin("2026-12-03", "早报"), fin("2026-12-03", "午报"), fin("2026-12-03", "晚报")],
            [row("2026-12-03", "早报"), row("2026-12-03", "午报"), row("2026-12-03", "晚报")],
            [], [], "正向：三刊行齐全 → 必须零报告（防误杀）", tmp))

        res.append(run(
            "05", [fin("2026-12-02", "晚报")],
            [row("2026-12-02", "晚报", "0/1")],
            [], [], "正向：迟到行记 0/1 仍算「已覆盖」，缺行检测不判对错", tmp))

        res.append(run(
            "06", [fin("2026-12-02", "早报")],
            ["| 2026-12-02 早报 | 0/1 | 1/1 | 0／0 |", "| **累计（12月）** | **3/12** | **12/12** | **0／0** |"],
            [], [], "正向：有「累计」汇总行夹在中间，不得被当缺行也不得干扰", tmp))

        res.append(run(
            "07", [], [row("2026-12-04", "晚报")],
            [], [], "正向：日志为空 → 全集为空 → 不报（无日志时不该指控缺行）", tmp))

        res.append(run(
            "08", [fin("2026-12-04", "早报")],
            [row("2026-12-04", "早报", "1/1")],
            [], [], "正向：单期单行完全对齐", tmp))

        res.append(run(
            "09", [fin("2026-11-28", "晚报")],
            [row("2026-11-28", "晚报")],
            [], [], "正向：单条历史期次已覆盖，不因 CARD_EPOCH 判定而误报", tmp))

        # ---- C 补编行抵扣 ----
        res.append(run(
            "10", [fin("2026-12-03", "早报", "07:59:00"), fin("2026-12-03", "早报", "08:18:08")],
            [row("2026-12-03", "早报"), row("2026-12-03", "早报（读者质询后补编）", "0/1")],
            [], [], "补编行与主行共用 (日期,刊别)，两行都算覆盖，不重复计缺", tmp))

        res.append(run(
            "11", [fin("2026-12-02", "晚报", "21:00:39")],
            [row("2026-12-02", "晚报（读者质询后补编）", "0/1")],
            [], [], "只有补编行、无主行 → 仍算已覆盖（不因缺主行误报）", tmp))

        # ---- D 建卡日分界 ----
        res.append(run(
            "12", [fin("2026-11-24", "午报")],
            None,
            [], [("2026-11-24", "午报")],
            "早于建卡日的缺行归「历史」，不计入本次失败（红项改不动就会被忽略）", tmp))

        res.append(run(
            "13", [fin("2026-11-30", "午报")],
            [row("2026-11-30", "晚报")],
            [], [("2026-11-30", "午报")],
            "11-30 缺午报 → 历史档，不得混入当日失败", tmp))

        res.append(run(
            "14", [fin("2026-12-01", "早报")],
            [],
            [("2026-12-01", "早报")], [],
            "建卡日当天即 CARD_EPOCH，须计入本次（边界取 >=，不是 >）", tmp))

        res.append(run(
            "15", [fin("2026-11-30", "晚报"), fin("2026-12-04", "午报")],
            [row("2026-11-30", "晚报")],
            [("2026-12-04", "午报")], [],
            "历史与当日各缺一处 → 两边分别落位，不许混在一起", tmp))

        # ---- E 脏输入不得崩 ----
        # 【措施 53 变更】原样本此处还塞了一条「新闻早报 stage」行，期望
        # 它被忽略。新口径下 stage 说明这一期在生产，**该记一行**，
        # 忽略它等于把漏发期（只有 stage、读者零收到）从检查里抹掉。
        # 故本组只留脏行，验证"脏输入不崩不误报"这个原意；
        # 「仅 stage 也必须记」由 test_denom53.py 的 A2 专门覆盖。
        res.append(run(
            "16", ["这不是日志行", "", "2026-12-04 乱码\t没有刊名\tfinish\t0s\tx"],
            [row("2026-12-04", "晚报")],
            [], [], "脏行/空行/无刊名行全部忽略，不崩不误报", tmp))

        res.append(run(
            "17", [fin("2026-12-04", "早报")],
            ["| 2026-12-04 早报 | 缺列 |", "| 随便 | 什么 |"],
            [], [], "指标表列数≠4 的坏行直接跳过，不因它崩掉也不因它报缺", tmp))

        # ---- F 真实仓库回放 ----
        orig = sc.BASE
        sc.BASE = ROOT
        try:
            now, old = sc.check_missing_rows()
        finally:
            sc.BASE = orig
        real_ok = all(d >= sc.CARD_EPOCH for d, _ in now) and all(d < sc.CARD_EPOCH for d, _ in old)
        print(f"  {'✅' if real_ok else '❌'} 18｜真实仓库回放：当日缺 {len(now)} 期、历史缺 {len(old)} 处，"
              f"分界清楚｜now={now} old={old}")
        res.append(real_ok)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("=" * 68)
    print(f"共 {len(res)} 组，通过 {sum(res)}，失败 {len(res) - sum(res)}")
    return 0 if all(res) else 1


if __name__ == "__main__":
    sys.exit(main())