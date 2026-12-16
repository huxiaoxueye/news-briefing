# -*- coding: utf-8 -*-
"""措施 53 边界样本：复盘卡「应记期次」的分母必须独立于分子

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测函数：daybrief._should_record(day) -> list[str]
          daybrief.review_covered(day) -> dict（含「多记」与结构守卫）

背景（2026-12-06）：
    daybrief.py 第四段当天印出：

        ✅ 指标表 2/1 期齐（早报、晚报）

    分子 2、分母 1，比值大于 1，还打了 ✅。这不是算错，是**分母的定义
    让最该被记的那一期从统计范围里消失了**：

      旧口径 应出刊 = 当日日志里出现过 action == "finish" 的刊别
      当日实况 晚报 21:00:11、21:00:19 两笔 finish-FAILED（读者零收到），
               — 它不是"没出刊"，是"出了、没送到"，恰恰最该有一行记录；
               却因为没有**成功** finish 而掉出分母。
               而指标表里明明写着它 → 2/1。

    与前几日三条措施是同一根因的第四段，方向越来越隐蔽：
      49 「该有的行没进检查范围」——集合没和全集对账
      51 「别处的行被当成本处的行」——两张表加成一个数
      53 「把分母缩到分子那么大」——缺什么都不会被算出来
    共同点只有一句话：**检查范围的边界由被检查的东西自己决定。**

分组：
  A 当日实况（晚报推送失败必须算「该记」）——本条要防的就是它
  B 正向防误杀：三刊齐／只出两刊／只出一刊，不许乱报缺
  C 分子大于分母：必须判「多记」，不许判齐
  D 分母独立性的直接验证：_should_record 不看推送成功与否
  E 脏输入不得崩
  F 真实仓库回放

运行：python tests/test_denom53.py
"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import daybrief as db  # noqa: E402

DAY = "2026-12-06"
IND_HDR = ("## 一、本期三个观察指标（每期更新首行）\n\n"
           "| 期次 | 准时发布率 | 复盘留痕率 | A 级差错 |\n|---|---|---|---|\n")
ASK_HDR = ("## 二、三问记录\n\n"
           "| 日期 | 刊次 | 最费时环节 | 侥幸躲过的差错 | 新学到的东西 | 明日改进动作 |\n"
           "|---|---|---|---|---|---|\n")
TAIL = "\n---\n\n## 三、本卡自身的使用约束\n\n| 约束 | 说明 |\n|---|---|\n"

# 各刊别在归档里的真实文件名（find_paper 按 05_归档/<ym>/<kind>_<day>.md 找）
ARCHIVE_NAME = {"早报": "新闻早报", "午报": "新闻午报", "晚报": "新闻晚报"}


def ind_row(kind, claim="1/1"):
    return f"| {DAY} {kind} | **{claim}** | 1/1 | 0／0 |"


def ask_row(kind):
    return f"| {DAY} | {kind} | 20:30 落首稿 | 无 | 学到了 | 动作 |"


def log_line(kind, action, hhmm="21:00:11"):
    """action 原样写：finish / finish-FAILED / stage / finish-BLOCKED ……"""
    return (f"{DAY} {hhmm}\t新闻{kind}_{DAY}.md\t{action}\t3.7s\t"
            f"https://x/y.html")


def build(tmp, logs, ind_kinds, ask_kinds, files=(), extra_ind=(), no_card=False):
    """搭最小仓库：publish_timing.log + 复盘卡 + 可选归档成稿。

    logs      [(刊别, action)]，按顺序写入日志
    files     归档里实际存在的成稿刊别（模拟 find_paper 命中）
    no_card   True 时不写复盘卡——「卡缺失」必须真的不写才有意义
    """
    t = os.path.join(tmp, "07_临时")
    arc = os.path.join(tmp, "05_归档", DAY[:7])
    os.makedirs(t, exist_ok=True)
    os.makedirs(arc, exist_ok=True)
    with open(os.path.join(t, "publish_timing.log"), "w", encoding="utf-8") as f:
        for k, a in logs:
            f.write(log_line(k, a) + "\n")
    for k in files:
        with open(os.path.join(arc, f"{ARCHIVE_NAME[k]}_{DAY}.md"), "w",
                  encoding="utf-8") as f:
            f.write("# 稿\n")
    if no_card:
        return t, arc
    rows = "".join(ind_row(k) + "\n" for k in ind_kinds)
    rows += "".join(r + "\n" for r in extra_ind)
    body = IND_HDR + rows + "\n---\n\n"
    body += ASK_HDR + "".join(ask_row(k) + "\n" for k in ask_kinds) + TAIL
    with open(os.path.join(t, f"日复盘卡_{DAY[:7]}.md"), "w", encoding="utf-8") as f:
        f.write(body)
    return t, arc


def clean(tmp):
    for fn in os.listdir(tmp):
        p = os.path.join(tmp, fn)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)


def run(name, logs, ind_kinds, ask_kinds, want_should, want_miss, want_over,
        note, tmp, files=(), **kw):
    clean(tmp)
    _, arc = build(tmp, logs, ind_kinds, ask_kinds, files=files, **kw)
    orig_tmp, orig_arc = db.TMP, db.ARCHIVE
    db.TMP, db.ARCHIVE = os.path.join(tmp, "07_临时"), os.path.dirname(arc)
    try:
        r = db.review_covered(DAY)
    finally:
        db.TMP, db.ARCHIVE = orig_tmp, orig_arc
    got_should = sorted(set(r["应出刊"]))
    got_miss = sorted(set(r["缺期"]))
    got_over = sorted(set(r.get("多记", [])))
    ok = (got_should == sorted(set(want_should))
          and got_miss == sorted(set(want_miss))
          and got_over == sorted(set(want_over)))
    flag = "✅" if ok else "❌"
    print(f"  {flag} {name}｜{note}")
    if not ok:
        print(f"      期望 应记={sorted(want_should)} 缺={sorted(want_miss)} "
              f"多记={sorted(want_over)}")
        print(f"      实得 应记={got_should} 缺={got_miss} 多记={got_over}")
    return ok


def main():
    tmp = tempfile.mkdtemp(prefix="d53_")
    res = []
    A = res.append

    # ── A 当日实况：晚报两笔 finish-FAILED，指标表记了早报与晚报 ──
    A(run("A1 当日实况（晚报推送失败、指标表 2 行）",
          [("早报", "finish"), ("晚报", "finish-FAILED"),
           ("晚报", "finish-FAILED")],
          ["早报", "晚报"], ["早报", "晚报"],
          ["早报", "晚报"], [], [],
          "旧口径分母只有早报 → 印出「2/1 期齐 ✅」", tmp))

    # A2 晚报只有 stage、无任何 finish：出刊了但没发，仍该记
    A(run("A2 晚报仅 stage（页面已上线、未推送）",
          [("早报", "finish"), ("晚报", "stage")],
          ["早报", "晚报"], ["早报", "晚报"],
          ["早报", "晚报"], [], [],
          "有 stage 就说明这一期在生产，不能从分母消失", tmp))

    # A3 有归档成稿但日志一片空白（日志丢了／换机器）
    A(run("A3 有稿无日志（归档在、日志空）",
          [], ["早报"], ["早报"], ["早报"], [], [],
          "成稿都出来了，指标表就该有它一行", tmp, files=["早报"]))

    # ── B 正向防误杀 ──
    A(run("B1 三刊齐（正向）",
          [("早报", "finish"), ("午报", "finish"), ("晚报", "finish")],
          ["早报", "午报", "晚报"], ["早报", "午报", "晚报"],
          ["早报", "午报", "晚报"], [], [],
          "完整记录不得误报", tmp))
    A(run("B2 只出两刊、指标齐（正向）",
          [("早报", "finish"), ("晚报", "finish")],
          ["早报", "晚报"], ["早报", "晚报"],
          ["早报", "晚报"], [], [],
          "午报未出刊时不该要求它有一行", tmp))
    A(run("B3 只出晚报（正向）",
          [("晚报", "finish")], ["晚报"], ["晚报"],
          ["晚报"], [], [],
          "最小规模正常日", tmp))
    A(run("B4 三刊齐＋补编行（正向）",
          [("早报", "finish"), ("午报", "finish"), ("晚报", "finish")],
          ["早报", "午报", "晚报"], ["早报", "午报", "晚报"],
          ["早报", "午报", "晚报"], [], [],
          "同刊别多一行（补编）不得算成多记", tmp,
          extra_ind=[ind_row("早报", "0/1")]))
    A(run("B5 有稿但指标表也记齐了（正向）",
          [("早报", "finish"), ("晚报", "finish-FAILED")],
          ["早报", "晚报"], ["早报", "晚报"],
          ["早报", "晚报"], [], [],
          "推送失败的期次记了行，就是齐——不能因为它失败就报缺", tmp,
          files=["早报", "晚报"]))

    # ── C 分子大于分母：必须报「多记」，不许判齐 ──
    A(run("C1 指标表记了不该记的刊（结构守卫）",
          [("早报", "finish")], ["早报", "午报"], ["早报"],
          ["早报"], [], ["午报"],
          "午报既无成稿也无日志，那一行是从别处挪来的", tmp))
    A(run("C2 全都没有、指标表却有行",
          [], ["早报", "晚报"], ["早报"],
          [], [], ["早报", "晚报"],
          "当日什么都没发生时，任何一行都该被质疑", tmp))

    # ── D 分母独立性的直接验证 ──
    clean(tmp)
    build(tmp, [("早报", "finish"), ("晚报", "finish-FAILED")],
          ["早报", "晚报"], ["早报", "晚报"])
    orig_tmp, orig_arc = db.TMP, db.ARCHIVE
    db.TMP = os.path.join(tmp, "07_临时")
    db.ARCHIVE = os.path.join(tmp, "05_归档")
    try:
        sr = db._should_record(DAY)
    finally:
        db.TMP, db.ARCHIVE = orig_tmp, orig_arc
    ok = sorted(sr) == ["早报", "晚报"]
    print(f"  {'✅' if ok else '❌'} D1 _should_record 不看推送成功与否｜"
          f"实得={sorted(sr)}")
    if not ok:
        print(f"      期望 ['午报' 不在内] 应为 ['早报', '晚报']")
    res.append(ok)

    # D2 结构守卫的正面：分子≤分母时不得报「多记」（防过度报错）
    A(run("D2 分子等于分母（正向）",
          [("早报", "finish")], ["早报"], ["早报"],
          ["早报"], [], [],
          "分子分母相等，不得报多记", tmp))

    # ── E 脏输入不得崩 ──
    A(run("E1 复盘卡缺失",
          [("早报", "finish")], [], [], ["早报"], ["早报"], [],
          "卡不在时不应崩，该记的期次全部报缺", tmp, no_card=True))
    A(run("E2 指标表首列无刊别",
          [("早报", "finish")], [], ["早报"], ["早报"], ["早报"], [],
          "首列认不出刊别，不算覆盖", tmp,
          extra_ind=["| 2026-12-06 | **1/1** | 1/1 | 0／0 |"]))
    A(run("E3 finish-BLOCKED 也算该记",
          [("早报", "finish"), ("晚报", "finish-BLOCKED-TRACE")],
          ["早报", "晚报"], ["早报", "晚报"],
          ["早报", "晚报"], [], [],
          "被门禁拦下说明这一期在生产，必须进分母", tmp))
    A(run("E4 finish-DRY 不算该记",
          [("早报", "finish"), ("晚报", "stage"), ("午报", "finish-DRY")],
          ["早报", "晚报"], ["早报", "晚报"],
          ["早报", "晚报"], [], [],
          "--dry-run 是验证动作（措施 31），不得把午报拉进分母；"
          "午报只有 dry、无 stage、无成稿 → 不进", tmp))

    # ── F 真实仓库回放 ──
    clean(tmp)
    real = db.review_covered(DAY)
    # 12-06 真实：早报出、午报未出、晚报推送失败。三刊里只有两刊该记。
    ok = (sorted(real["应出刊"]) == ["早报", "晚报"]
          and sorted(real["指标表期"]) == ["早报", "晚报"]
          and real["缺期"] == [] and real["多记"] == []
          and real["齐"] is True)
    print(f"  {'✅' if ok else '❌'} F1 真实仓库回放｜应记="
          f"{'、'.join(real['应出刊'])} 指标表={'、'.join(real['指标表期'])} "
          f"缺={real['缺期'] or '无'} 多记={real['多记'] or '无'} 齐={real['齐']}")
    if not ok:
        print("      期望 应记=['早报','晚报'] 指标表同 缺=[] 多记=[] 齐=True")
    res.append(ok)

    shutil.rmtree(tmp, ignore_errors=True)
    n_ok = sum(1 for x in res if x)
    print(f"\n{'-'*60}\n共 {len(res)} 组：通过 {n_ok}，失败 {len(res)-n_ok}")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())