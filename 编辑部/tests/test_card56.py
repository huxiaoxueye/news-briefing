# -*- coding: utf-8 -*-
"""措施 56 边界样本：复盘卡的「行」是否写在它该在的那张表里

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测：selfcheck.card_layout_problems()（复盘卡结构守卫）

背景（2026-12-09）：
    复盘卡两张表，列数不同：
        一、本期三个观察指标  4 列（期次｜准时发布率｜复盘留痕率｜A 级差错）
        二、三问记录          6 列（日期｜刊次｜最费时｜侥幸｜学到｜动作）
    12-09 的三问内容写了两行，**两行都在一节**（6 列），二节一行没有；
    早报那行干脆没写。当天两个工具同时报错，但报的是两件不同的事：
        daybrief  → 「三问记录 0 行」        （按节扫，二节空）
        --ontime  → 「列数 6≠4，未能判定」  （按列扫，6 列行读不懂）
    两条输出各自都对，合起来的自然读法却是「今天三问一字未写」——
    于是人会去补写，而补出来的行又会让累计再错一次（12-08 刚犯过）。

    这已是连续第三天：
        12-07 三问写进「四、月度小结」的 2 列表 → 报「三问仅 1 行」，当场搬回
        12-08 补早报／午报三问行（原只 1 行 → 3 行）
        12-09 三问两行写进指标表，二节空

    **内容写对了，位置写错了。** 三天三次，同一个动作。

分组：
  A 故障样本：与 12-09 同形态，必须报
      A1 三问的 6 列行写在一节
      A2 指标表的 4 列行写在二节
      A3 一节点数写错（如 5 列）——分类不明但列数不符，必须报
      A4 格内有裸竖线把行切开（措施 51 踩过的坑）
  B 正向样本（应保留，防误杀）：
      B1 标准卡：一节点 4 列、二节点 6 列——完全合规，不许报
      B2 表头行与分隔行不得当成数据行
      B3 累计行只有 4 列、且首列含「累计」，不得报（它由 check_sum_rows 管）
      B4 格内用 `\\|` 转义的字面竖线，切完仍是 6 列，不得报
      B5 单节只有表头没有数据行（当天还没记），不得报
      B6 全文没有第二节（旧格式卡），不得崩、不得报
  C 边界：两节都不存在、空文本
  D 脏输入不得崩

运行：python tests/test_card56.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from selfcheck import card_layout_problems, _split_md_row  # noqa: E402

IND_HDR = "| 期次 | 准时发布率 | 复盘留痕率 | A 级差错（本期／累计） |"
IND_SEP = "|---|---|---|---|"
ASK_HDR = "| 日期 | 刊次 | 最费时环节 | 侥幸躲过的差错 | 新学到的东西 | 明日改进动作 |"
ASK_SEP = "|---|---|---|---|---|---|"

PASS = []
FAIL = []


def check(name, text, expect_report, expect_n=None):
    got = card_layout_problems(text)
    ok = (bool(got) == expect_report)
    if ok and expect_n is not None:
        ok = (len(got) == expect_n)
    if ok:
        PASS.append(name)
        print(f"  ✅ {name}　报 {len(got)} 行")
    else:
        FAIL.append(name)
        print(f"  ❌ {name}　期望{'报' if expect_report else '不报'}"
              f"{'' if expect_n is None else f' {expect_n} 行'}，实得 {len(got)} 行")
        for g in got:
            print(f"       · {g}")


def card(ind_rows, ask_rows, with_sec2=True):
    s = "## 一、本期三个观察指标\n\n" + IND_HDR + "\n" + IND_SEP + "\n"
    for r in ind_rows:
        s += r + "\n"
    s += "\n---\n\n"
    if with_sec2:
        s += "## 二、三问记录\n\n" + ASK_HDR + "\n" + ASK_SEP + "\n"
        for r in ask_rows:
            s += r + "\n"
        s += "\n---\n\n"
    s += "## 三、本卡自身的使用约束\n\n略。\n"
    return s


def ind(day, kind, ratio="**1/1**", trail="1/1", err="0／0"):
    return f"| {day} {kind} | {ratio}（12:30 推送） | {trail} | {err} |"


def ask(day, kind, a="最费时：补条", b="侥幸：无", c="学到：X", d="动作：Y"):
    return f"| {day} | {kind} | {a} | {b} | {c} | {d} |"


print("措施 56　复盘卡结构守卫　边界样本")
print("=" * 68)

print("\n【A 故障样本：必须报】")
# A1：三问的 6 列行写在一节（12-09 原形态）
check("A1 三问 6 列行误入指标表", card(
    [ind("2026-12-09", "早报"), ask("2026-12-09", "午报")],
    [ask("2026-12-09", "晚报")],
), True, 1)

# A2：指标表 4 列行写在二节
check("A2 指标 4 列行误入三问表", card(
    [ind("2026-12-09", "早报")],
    [ask("2026-12-09", "午报"), ind("2026-12-09", "晚报")],
), True, 1)

# A3：一节点数 5 列，分类不明
check("A3 指标表出现 5 列行", card(
    [ind("2026-12-09", "早报"), "| 2026-12-09 午报 | 1/1 | 1/1 | 0／0 | 多余 |"],
    [ask("2026-12-09", "晚报")],
), True, 1)

# A4：格内裸竖线把行切开（措施 51 踩过的坑）
check("A4 格内裸竖线切开指标行", card(
    [ind("2026-12-09", "早报"),
     "| 2026-12-09 午报 | 1/1（正则 a|b 未转义） | 1/1 | 0／0 |"],
    [ask("2026-12-09", "晚报")],
), True, 1)

print("\n【B 正向样本：应保留，不许误杀】")
# B1：完全合规
check("B1 标准卡（一节 4 列／二节 6 列）", card(
    [ind("2026-12-09", "早报"), ind("2026-12-09", "午报"), ind("2026-12-09", "晚报")],
    [ask("2026-12-09", "早报"), ask("2026-12-09", "午报"), ask("2026-12-09", "晚报")],
), False, 0)

# B2：表头与分隔行不得当数据行（B1 已隐含，这里再单独钉一次：只有表头）
check("B2 只有表头与分隔行", card([], []), False, 0)

# B3：累计行 4 列、首列含「累计」→ 不报
check("B3 累计行不参与判定", card(
    [ind("2026-12-09", "早报"),
     "| **累计（12月）** | **16/27** | **28/28** | **0／0** |"],
    [ask("2026-12-09", "早报")],
), False, 0)

# B4：格内用转义竖线，仍在 6 列内
check("B4 转义竖线 \\| 不切格", card(
    [ind("2026-12-09", "早报")],
    [ask("2026-12-09", "午报", a="最费时：正则 a\\|b 处理")],
), False, 0)

# B5：二节只有表头，当天还没记 → 不报（这一项只管版面，不管缺行）
check("B5 二节只有表头视为待记", card(
    [ind("2026-12-09", "早报")],
    [],
), False, 0)

# B6：没有第二节的旧格式卡 → 不得崩、不得报
check("B6 无第二节的旧卡", card(
    [ind("2026-12-09", "早报")],
    [],
    with_sec2=False,
), False, 0)

print("\n【C 边界】")
check("C1 空文本", "", False, 0)
check("C2 两节都不存在", "# 只有标题\n\n什么都没有。\n", False, 0)

print("\n【D 脏输入】")
check("D1 一节点内容为空", "## 一、指标\n\n## 二、三问\n\n", False, 0)
check("D2 表格行只有一根竖线", card(
    [ind("2026-12-09", "早报"), "|"],
    [ask("2026-12-09", "午报")],
), False, 0)

print("\n" + "=" * 68)
print(f"通过 {len(PASS)} 组　失败 {len(FAIL)} 组")
if FAIL:
    print("失败：" + "、".join(FAIL))
    sys.exit(1)
print("全部通过。")