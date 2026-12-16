# -*- coding: utf-8 -*-
"""措施 62 边界样本：复盘卡「行写在了错的小节」守卫

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测：selfcheck.card_misplaced_rows()（全文错位守卫）

背景（2026-12-14）：
    措施 56 只扫「一、」「二、」两节内部的列数。12-14 早报、午报两行三问
    内容齐全（6 列），却被追加到文末「四、月度小结」的 2 列表下面。
    daybrief 按二节扫 → 报「三问 0 期」；--ontime 56 扫两节 → 报「0 行错位」。
    两套判据都干净，唯独没人在问「这行写在哪个小节」。这是 12-07 同形态
    的第 50 周周学习点名的「下周第一项」。

分组：
  A 故障样本：三问行 / 指标行写在错的小节，必须报
      A1 三问 6 列行写进「四、月度小结」（12-14 原形态）
      A2 三问 6 列行写在文首、无任何小节
      A3 三问行写进「三、本卡自身的使用约束」
      A4 指标 4 列行写进「二、三问记录」
      A5 指标 4 列行写进「四、月度小结」
  B 正向样本（应保留，防误杀）
      B1 标准卡：三问全在二节、指标全在一节 —— 不报
      B2 月度小结自己的 2 列表行 —— 不报
      B3 累计行、表头、分隔行 —— 不报
      B4 三问格内含日期文字（首列才是纯日期，正文字段不算） —— 不报
      B5 带「补编／重编」的期次行仍在一节 —— 不报
      B6 只有表头、没有任何数据行 —— 不报
      B7 无小节标题的旧格式卡（无数据行） —— 不报
  C 边界
      C1 空文本
      C2 只有小节标题
  D 脏输入不得崩
      D1 只有一根竖线
      D2 blockquote 里的日期文字（> 开头） —— 不报

运行：python tests/test_misplaced62.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from selfcheck import card_misplaced_rows  # noqa: E402

PASS = []
FAIL = []


def check(name, text, expect_report, expect_n=None):
    got = card_misplaced_rows(text)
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


def ind(day, kind, ratio="**1/1**"):
    return f"| {day} {kind} | {ratio}（12:30 推送） | 1/1 | 0／0 |"


def ask(day, kind, a="最费时：补条"):
    return f"| {day} | {kind} | {a} | 侥幸：无 | 学到：X | 动作：Y |"


S1 = "## 一、本期三个观察指标\n\n| 期次 | 准时发布率 | 复盘留痕率 | A 级差错 |\n|---|---|---|---|\n"
S2 = "\n## 二、三问记录\n\n| 日期 | 刊次 | 最费时环节 | 侥幸躲过的差错 | 新学到的东西 | 明日改进动作 |\n|---|---|---|---|---|---|\n"
S3 = "\n## 三、本卡自身的使用约束\n\n略。\n"
S4 = "\n## 四、月度小结（月末填）\n\n| 项目 | 内容 |\n|---|---|\n| 本月记录期数 | 待月末 |\n"


def card(ind_rows, ask_rows):
    s = S1
    for r in ind_rows:
        s += r + "\n"
    s += S2
    for r in ask_rows:
        s += r + "\n"
    return s + S3 + S4


print("措施 62　复盘卡全文错位守卫　边界样本")
print("=" * 68)

print("\n【A 故障样本：必须报】")
# A1：12-14 原形态——三问两行写进四节
check("A1 三问行写进四、月度小结（12-14 原形态）",
      card([ind("2026-12-14", "早报")], []) + ask("2026-12-14", "早报") + "\n", True, 1)
# A2：写在文首、无任何小节
check("A2 三问行写在文首无小节",
      ask("2026-12-14", "早报") + "\n" + card([], []), True, 1)
# A3：写进三节
check("A3 三问行写进三节",
      S1 + S2 + "\n## 三、使用约束\n\n" + ask("2026-12-14", "早报") + "\n", True, 1)
# A4：指标行写进二节
check("A4 指标行写进二节",
      card([], [ind("2026-12-14", "早报")]), True, 1)
# A5：指标行写进四节
check("A5 指标行写进四节",
      card([], []) + ind("2026-12-14", "早报") + "\n", True, 1)

print("\n【B 正向样本：应保留，不许误杀】")
# B1：标准卡
check("B1 标准卡（三问在二节、指标在一节）",
      card([ind("2026-12-14", "早报"), ind("2026-12-14", "午报")],
           [ask("2026-12-14", "早报"), ask("2026-12-14", "午报")]), False, 0)
# B2：月度小结自己的 2 列行
check("B2 月度小结 2 列表行不误报",
      card([ind("2026-12-14", "早报")], [ask("2026-12-14", "早报")]), False, 0)
# B3：累计行、表头、分隔行
check("B3 累计／表头／分隔行不误报",
      card([ind("2026-12-14", "早报"),
            "| **累计（12月）** | **25/37** | **35/35** | **0／0** |"],
           [ask("2026-12-14", "早报")]), False, 0)
# B4：三问正文字段里含日期，首列才是判据
check("B4 三问正文含日期文字不误报",
      card([ind("2026-12-14", "早报")],
           [ask("2026-12-14", "早报", a="最费时：核对 2026-12-13 公告")]), False, 0)
# B5：带补编的期次行在一节
check("B5 补编期次行在一节不误报",
      card([ind("2026-12-14", "早报"), ind("2026-12-14", "早报（补编）")],
           [ask("2026-12-14", "早报")]), False, 0)
# B6：只有表头
check("B6 只有表头视为待记", card([], []), False, 0)
# B7：无小节标题、无数据行
check("B7 无小节标题旧卡不误报", "# 只有标题\n\n什么都没有。\n", False, 0)

print("\n【C 边界】")
check("C1 空文本", "", False, 0)
check("C2 只有小节标题", "## 一、指标\n\n## 二、三问\n", False, 0)

print("\n【D 脏输入】")
check("D1 只有一根竖线", card([ind("2026-12-14", "早报"), "|"],
                            [ask("2026-12-14", "早报")]), False, 0)
check("D2 blockquote 日期文字不误报",
      card([ind("2026-12-14", "早报")], [ask("2026-12-14", "早报")])
      + "\n> 2026-12-13 08:03 补记：某行写在别处。\n", False, 0)

print("\n" + "=" * 68)
print(f"通过 {len(PASS)} 组　失败 {len(FAIL)} 组")
if FAIL:
    print("失败：" + "、".join(FAIL))
    sys.exit(1)
print("全部通过。")
