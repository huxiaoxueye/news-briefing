# -*- coding: utf-8 -*-
"""措施 51 边界样本：复盘卡「累计行」须由同表明细求和得出

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测函数：selfcheck.check_sum_rows(path) -> list

背景（2026-12-05）：
    卡里手写累计「3/16」。同表 21 行逐行相加实为 8/21（剔除补编为主行 8/15）。
    这个 3/16 自 12-04 起被写进三份全天总结、写进复盘卡的更正说明，
    却从未与它自己的明细行对过账。

    这是同一个病的第三层：
        措施 49 —— 该有的行没进检查范围（缺行）
        措施 51 前半 —— 别处的行被当成这里的行（三问表充指标表）
        本条       —— 汇总数与明细互不校验
    三层一句话：**让缺看起来像不缺，让错看起来像对得上。**

分组：
  A 真错必须抓到（3/16 的实况）
  B 正向：两种口径任一吻合即通过（防误杀）
  C 补编行是否独立计属人为约定，不得因此判错
  D 无累计行／无明细行：不判，不许报错也不许假通过
  E 脏输入不得崩（列数坏、累计行无数字）
  F 真实仓库回放

运行：python tests/test_sum51.py
"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import selfcheck as sc  # noqa: E402

HDR = ("## 一、本期三个观察指标（每期更新首行）\n\n"
       "| 期次 | 准时发布率 | 复盘留痕率 | A 级差错 |\n|---|---|---|---|\n")
TAIL = "\n---\n\n## 二、三问记录\n\n| 日期 | 刊次 |\n|---|---|\n"


def r(day, kind, claim):
    return f"| {day} {kind} | **{claim}** | 1/1 | 0／0 |"


def total(claim):
    return f"| **累计（12月）** | **{claim}**　<sub>说明</sub> | **21/21** | **0／0** |"


def run(name, rows, tot, want_bad, note, tmp):
    for fn in os.listdir(tmp):
        p = os.path.join(tmp, fn)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    fp = os.path.join(tmp, "日复盘卡_2026-12.md")
    body = HDR + "".join(x + "\n" for x in rows)
    if tot is not None:
        body += total(tot) + "\n"
    open(fp, "w", encoding="utf-8").write(body + TAIL)
    got = sc.check_sum_rows(fp)
    ok = (len(got) > 0) == want_bad
    print(f"  {'✅' if ok else '❌'} {name}｜{note}")
    if not ok:
        print(f"      期望 {'报错' if want_bad else '通过'}，实得 {got}")
    return ok


def main():
    tmp = tempfile.mkdtemp(prefix="s51_")
    res = []
    A = res.append

    # A 真错：当日实况（21 行 8/21，累计却写 3/16）
    rows_A = ([r("2026-12-01", "早报", "0/1"), r("2026-12-01", "午报", "1/1"),
               r("2026-12-01", "晚报", "0/1"), r("2026-12-02", "早报", "0/1"),
               r("2026-12-02", "午报", "0/1"), r("2026-12-02", "晚报", "1/1"),
               r("2026-12-03", "早报", "1/1"), r("2026-12-03", "午报", "1/1"),
               r("2026-12-03", "晚报", "0/1"), r("2026-12-04", "早报", "0/1"),
               r("2026-12-04", "午报", "1/1"), r("2026-12-04", "晚报", "1/1"),
               r("2026-12-05", "早报", "0/1"), r("2026-12-05", "午报", "1/1"),
               r("2026-12-05", "晚报", "1/1")])
    A(run("A1 当日实况：主行 8/15，累计写 3/16", rows_A, "3/16", True,
          "本条要防的就是它——手填累计与明细无关", tmp))
    A(run("A2 累计少算一（8/15 写成 7/15）",
          rows_A, "7/15", True, "差一行也必须报", tmp))
    A(run("A3 累计多算一（8/15 写成 9/15）",
          rows_A, "9/15", True, "反向同样报", tmp))

    # B 正向：两口径任一吻合即通过
    A(run("B1 主行口径吻合（8/15）", rows_A, "8/15", False,
          "剔除补编后对得上，必须放行", tmp))
    rows_B = rows_A + [r("2026-12-04", "早报（补编）", "0/1"),
                       r("2026-12-05", "早报（补编）", "0/1"),
                       r("2026-12-05", "午报（补编）", "0/1"),
                       r("2026-12-05", "晚报（补编）", "0/1"),
                       r("2026-12-05", "早报（重编）", "0/1"),
                       r("2026-12-05", "午报（重编）", "0/1")]
    A(run("B2 全部行口径吻合（8/21）", rows_B, "8/21", False,
          "含补编行独立计时也必须放行", tmp))
    A(run("B3 全部行不吻合但主行吻合", rows_B, "8/15", False,
          "两种口径只要一种对得上就通过", tmp))
    A(run("B4 全对（3/3）", [r("2026-12-05", "早报", "1/1"),
                            r("2026-12-05", "午报", "1/1"),
                            r("2026-12-05", "晚报", "1/1")], "3/3", False,
          "最小规模全准时", tmp))
    A(run("B5 全错但累计如实（0/3）", [r("2026-12-05", "早报", "0/1"),
                                      r("2026-12-05", "午报", "0/1"),
                                      r("2026-12-05", "晚报", "0/1")], "0/3", False,
          "全不准时但账对得上，不是本项管的事", tmp))

    # C 补编行
    A(run("C1 补编行不独立计（主行 3/3、累计 3/3）",
          [r("2026-12-05", "早报", "1/1"), r("2026-12-05", "午报", "1/1"),
           r("2026-12-05", "晚报", "1/1"),
           r("2026-12-05", "早报（补编）", "0/1")], "3/3", False,
          "补编行 0/1 不该把主行口径拖下水", tmp))

    # D 缺失
    A(run("D1 无累计行", rows_A, None, False, "没写累计就不判，不假通过", tmp))
    A(run("D2 有累计无明细", [], "3/16", False, "空表不判，防误伤初始化中的卡", tmp))

    # E 脏输入
    A(run("E1 累计行非 N/M 格式",
          rows_A, "见说明", False, "认不出就不判，不崩", tmp))
    A(run("E2 明细行首列无刊别",
          ["| 2026-12-05 | **1/1** | 1/1 | 0／0 |"], "1/1", False,
          "不是期次的行不计入明细", tmp))

    # F 真实仓库回放
    real = sc.check_sum_rows()
    ok = (real == [])
    print(f"  {'✅' if ok else '❌'} F1 真实仓库回放｜"
          f"{'通过（累计与明细一致）' if ok else real}")
    res.append(ok)

    shutil.rmtree(tmp, ignore_errors=True)
    n_ok = sum(1 for x in res if x)
    print(f"\n{'-'*60}\n共 {len(res)} 组：通过 {n_ok}，失败 {len(res)-n_ok}")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())