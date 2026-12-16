# -*- coding: utf-8 -*-
"""措施 51 边界样本：复盘卡「指标表」与「三问表」必须分开读数

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测函数：daybrief.review_covered(day) -> dict

背景（2026-12-05）：
    `review_covered()` 旧实现是 `re.findall(r"^\\|.*" + day, 全文)` 数行。
    12-05 数出 4 行、印「✅ 已有本日记录（4 行）」，但 4 行里只有 1 行在
    指标表，另 3 行是三问表。相隔两分钟的 `selfcheck --ontime` 同时报
    「[A] 2 期有发布日志却无指标表行」。**同一份卡，一个说齐、一个说缺两期。**

    这与措施 49 是同一个病的两端：49 是"该有的行没进检查范围"，
    本条是"别处的行被当成了这里的行"。两句合起来是一句话——
    **让缺看起来像不缺。**

分组：
  A 当日实况（必须判缺 2 期）——本条要防的就是它
  B 正向样本：三期齐，不许报缺（防误杀）
  C 三问表不得充作指标表（旧 bug 的正面复现）
  D 只出两刊／只出一刊：按日志实际期次判，不硬求 3
  E 脏输入不得崩（卡缺、"一、"节缺、列数坏）
  F 真实仓库回放

运行：python tests/test_review51.py
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import daybrief as db  # noqa: E402

DAY = "2026-12-05"
IND_HDR = ("## 一、本期三个观察指标（每期更新首行）\n\n"
           "| 期次 | 准时发布率 | 复盘留痕率 | A 级差错 |\n|---|---|---|---|\n")
ASK_HDR = ("## 二、三问记录\n\n"
           "| 日期 | 刊次 | 最费时环节 | 侥幸躲过的差错 | 新学到的东西 | 明日改进动作 |\n"
           "|---|---|---|---|---|---|\n")
TAIL = "\n---\n\n## 三、本卡自身的使用约束\n\n| 约束 | 说明 |\n|---|---|\n"


def ind_row(kind, claim="1/1"):
    return f"| {DAY} {kind} | **{claim}** | 1/1 | 0／0 |"


def ask_row(kind):
    return f"| {DAY} | {kind} | 20:30 落首稿 | 无 | 学到了 | 动作 |"


def fin_line(kind, hhmm="21:00:37"):
    return f"{DAY} {hhmm}\t新闻{kind}_{DAY}.md\tfinish\t3.7s\thttps://x/y.html"


def build(tmp, fin_kinds, ind_kinds, ask_kinds, extra_ind=(), no_ind_sec=False):
    """搭最小仓库：publish_timing.log + 一张复盘卡。"""
    t = os.path.join(tmp, "07_临时")
    os.makedirs(t, exist_ok=True)
    # 【措施 53】空归档必须显式造出来。新口径「有归档成稿也算应记」会去
    # 归档找稿；目录不存在时 find_paper 会落到真实仓库，读到 12-05 的真稿，
    # 于是每组都被真实数据污染（三刊全报缺）。与 12-05 那次「卡片缺
    # 后续 ## 节」同属脚手架只桩一半环境——失败看着像被测函数坏了。
    os.makedirs(os.path.join(tmp, "05_归档", DAY[:7]), exist_ok=True)
    with open(os.path.join(t, "publish_timing.log"), "w", encoding="utf-8") as f:
        for k in fin_kinds:
            f.write(fin_line(k) + "\n")
    body = ""
    if not no_ind_sec:
        rows = "".join(ind_row(k) + "\n" for k in ind_kinds)
        rows += "".join(r + "\n" for r in extra_ind)
        body += IND_HDR + rows + "\n---\n\n"
    body += ASK_HDR + "".join(ask_row(k) + "\n" for k in ask_kinds) + TAIL
    with open(os.path.join(t, f"日复盘卡_{DAY[:7]}.md"), "w", encoding="utf-8") as f:
        f.write(body)
    return t


def run(name, fin_kinds, ind_kinds, ask_kinds, want_miss, want_ind,
        want_ask, note, tmp, **kw):
    for fn in os.listdir(tmp):
        p = os.path.join(tmp, fn)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    build(tmp, fin_kinds, ind_kinds, ask_kinds, **kw)
    orig = db.TMP
    orig_arc = db.ARCHIVE
    db.TMP = os.path.join(tmp, "07_临时")
    db.ARCHIVE = os.path.join(tmp, "05_归档")
    try:
        r = db.review_covered(DAY)
    finally:
        db.TMP = orig
        db.ARCHIVE = orig_arc
    got_miss = sorted(set(r["缺期"]))
    got_ind = sorted(set(r["指标表期"]))
    got_ask = r["三问行"]
    ok = (got_miss == sorted(set(want_miss)) and got_ind == sorted(set(want_ind))
          and got_ask == want_ask)
    print(f"  {'✅' if ok else '❌'} {name}｜{note}")
    if not ok:
        print(f"      期望 缺={sorted(want_miss)} 指标表={sorted(want_ind)} 三问={want_ask}")
        print(f"      实得 缺={got_miss} 指标表={got_ind} 三问={got_ask}")
    return ok


def main():
    tmp = tempfile.mkdtemp(prefix="r51_")
    res = []
    A = res.append

    # A 当日实况：三期都发了，指标表只有晚报一行，三问三期齐
    A(run("A1 当日实况（晚报一行＋三问三行）",
          ["早报", "午报", "晚报"], ["晚报"], ["早报", "午报", "晚报"],
          ["早报", "午报"], ["晚报"], 3,
          "旧实现报「已有 4 行」而指标表只覆盖 1/3 期", tmp))

    # A2 一周期的指标表都没有，只有三问（最坏形态：看着"记了"）
    A(run("A2 指标表全空、三问齐",
          ["早报", "午报", "晚报"], [], ["早报", "午报", "晚报"],
          ["早报", "午报", "晚报"], [], 3,
          "三问表再齐也不能顶指标表", tmp))

    # B 正向：三期齐，不许报缺（防误杀）
    A(run("B1 三刊齐（正向）",
          ["早报", "午报", "晚报"], ["早报", "午报", "晚报"],
          ["早报", "午报", "晚报"], [], ["早报", "午报", "晚报"], 3,
          "完整记录不得误报", tmp))
    A(run("B2 三刊齐＋补编行（正向）",
          ["早报", "午报", "晚报"], ["早报", "午报", "晚报"],
          ["早报", "午报", "晚报"], [],
          ["早报", "午报", "晚报"], 3,
          "同一刊别多一行（补编）不得算成缺行", tmp,
          extra_ind=[ind_row("早报", "0/1")]))
    A(run("B3 只出两刊、指标齐（正向）",
          ["午报", "晚报"], ["午报", "晚报"], ["午报", "晚报"],
          [], ["午报", "晚报"], 2,
          "早报未出刊时不该要求它有一行", tmp))

    # C 三问表充指标表（旧 bug 正面复现）
    A(run("C1 三问三行、指标零行",
          ["早报", "午报", "晚报"], [], ["早报", "午报", "晚报"],
          ["早报", "午报", "晚报"], [], 3,
          "旧实现这里也会报 3 行、判「已记」", tmp))

    # D 只出一刊
    A(run("D1 只出晚报且已记（正向）",
          ["晚报"], ["晚报"], ["晚报"], [], ["晚报"], 1,
          "最小规模正常日", tmp))
    A(run("D2 只出晚报但没记",
          ["晚报"], [], [], ["晚报"], [], 0,
          "出了刊没记，必须报", tmp))

    # E 脏输入
    A(run("E1 指标表节缺失",
          ["早报"], [], ["早报"], ["早报"], [], 1,
          "节被写坏时按缺行报，不崩", tmp, no_ind_sec=True))
    A(run("E2 指标表行首列无刊别",
          ["早报"], [], [], ["早报"], [], 0,
          "期次识别不出即不算覆盖", tmp, extra_ind=["| 2026-12-05 | **1/1** | 1/1 | 0／0 |"]))

    # F 真实仓库回放
    for fn in os.listdir(tmp):
        p = os.path.join(tmp, fn)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    real = db.review_covered(DAY)
    # 真实仓库的期望值随事实变化：12-05 21:30 补进早报／午报两行后，
    # 缺行应为空、指标表应为三期齐。这一组是在**验证修复没有把真实数据读坏**，
    # 不是在钉死某一天的数值——故断言的是「三者一致」这个结构性质。
    ok = (real["缺期"] == []
          and sorted(real["指标表期"]) == ["午报", "早报", "晚报"]
          and real["三问行"] == 3 and real["齐"] is True)
    print(f"  {'✅' if ok else '❌'} F1 真实仓库回放｜"
          f"缺={real['缺期'] or '无'} 指标表={'、'.join(real['指标表期'])} "
          f"三问={real['三问行']} 齐={real['齐']}")
    if not ok:
        print("      期望 缺=[] 指标表=['午报','早报','晚报'] 三问=3 齐=True")
    res.append(ok)

    shutil.rmtree(tmp, ignore_errors=True)
    n_ok = sum(1 for x in res if x)
    print(f"\n{'-'*60}\n共 {len(res)} 组：通过 {n_ok}，失败 {len(res)-n_ok}")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())