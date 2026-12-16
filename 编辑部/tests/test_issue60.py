# -*- coding: utf-8 -*-
"""措施 60 边界样本：应出刊三刊中「零痕迹缺刊」检测。

判据：三刊固定集合里，同时无成稿、无当日日志动作、无留痕单，才判缺。
凡是留下任何一种痕迹的（含 finish-FAILED、只 stage、只有留痕单），
都不算缺刊——把「出了没送到」说成「没出」会把事故说轻。

运行：python tests/test_issue60.py
"""
import os
import sys
import tempfile
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import selfcheck as sc

DAY = "2026-12-12"
KINDS = ("新闻早报", "新闻午报", "新闻晚报")


def _line(kind, action="finish", stamp=DAY + " 08:00:00"):
    return f"{stamp}\t{kind}_{DAY}.md\t{action}\t1.0s\thttps://x"


def _setup(tmp, paper=(), trace=(), log=None):
    """paper/trace 传短名（'早'/'午'/'晚'）；log=None 表示日志文件不存在。"""
    for sub in ("07_临时", "05_归档"):
        os.makedirs(os.path.join(tmp, sub), exist_ok=True)
    for k in paper:
        with open(os.path.join(tmp, "05_归档", f"新闻{k}报_{DAY}.md"),
                  "w", encoding="utf-8") as f:
            f.write("稿")
    for k in trace:
        with open(os.path.join(tmp, "07_临时", f"留痕_{DAY}_新闻{k}报.md"),
                  "w", encoding="utf-8") as f:
            f.write("痕")
    if log is not None:
        with open(os.path.join(tmp, "07_临时", "publish_timing.log"),
                  "w", encoding="utf-8") as f:
            f.write("\n".join(log) + "\n")


CASES = []


def case(name, paper=(), trace=(), log=None, expect=(), note=""):
    CASES.append((name, paper, trace, log, expect, note))


# A. 故障形态：必须报出缺刊
case("A1 三刊全空（今日实况）", expect=KINDS, note="午报零痕迹的极端形态")
case("A2 午报零痕迹，早晚有稿", paper=("早", "晚"),
     log=[_line("新闻早报"), _line("新闻晚报")],
     expect=("新闻午报",), note="12-12 真实形态")
case("A3 早报有稿、晚报有留痕、午报全空", paper=("早",),
     trace=("晚",), expect=("新闻午报",),
     note="成稿与留痕各自命中，不得互相抵扣；晚报有留痕就不算缺")
case("A4 日志只有早报动作，其余两刊全空", log=[_line("新闻早报")],
     expect=("新闻午报", "新闻晚报"))

# B. 正向防误杀：有任一痕迹即不得判缺
case("B1 三刊均有成稿", paper=("早", "午", "晚"), expect=(),
     note="最常见的正常日")
case("B2 三刊均有日志动作、无成稿无留痕",
     log=[_line("新闻早报", "stage"), _line("新闻午报", "blocked"),
          _line("新闻晚报", "finish-FAILED")], expect=(),
     note="出了没送到不算缺刊，由第二节单列")
case("B3 午报只 stage 就停住", log=[_line("新闻午报", "stage")],
     expect=("新闻早报", "新闻晚报"),
     note="有生产动作，午报不得报缺；早晚两刊本就零痕迹，仍须报出")
case("B4 午报只有留痕单", trace=("午",),
     expect=("新闻早报", "新闻晚报"))
case("B5 午报成稿落在临时目录而非归档",
     expect=("新闻早报", "新闻晚报"), note="两处都算成稿，午报不得报缺")
case("B6 同刊多条日志（补编／重推）",
     log=[_line("新闻晚报", "stage"), _line("新闻晚报", "finish"),
          _line("新闻晚报", "duplicate")],
     expect=("新闻早报", "新闻午报"),
     note="补编行不制造新期次，晚报不得报缺")

# C. 边界与脏输入
case("C1 日志文件不存在", expect=KINDS)
case("C2 日志文件存在但为空", log=[], expect=KINDS)
case("C3 日志里有别的日期的同刊动作",
     log=[_line("新闻午报", stamp="2026-12-11 12:30:00")],
     expect=KINDS, note="跨日补推不得抵扣本日")
case("C4 日志里没有刊别的文件名",
     log=[f"{DAY} 12:00:00\t其他文件.txt\tfinish\t1s\thttps://x"],
     expect=KINDS, note="不认识的行不许算痕迹")
case("C5 脏行与正常行混杂",
     log=["garbage", "", _line("新闻早报"), "x\ty"],
     expect=("新闻午报", "新闻晚报"), note="脏行不得让整项检查崩掉")


def main():
    old_base = sc.BASE
    passed = failed = 0
    try:
        for name, paper, trace, log, expect, note in CASES:
            tmp = tempfile.mkdtemp(prefix="issue60_")
            try:
                if "C5" in name:
                    _setup(tmp, paper, trace, log)
                elif "B5" in name:
                    _setup(tmp, paper, trace, log)
                    with open(os.path.join(tmp, "07_临时", f"新闻午报_{DAY}.md"),
                              "w", encoding="utf-8") as f:
                        f.write("稿")
                else:
                    _setup(tmp, paper, trace, log)
                sc.BASE = tmp
                got = tuple(k for _d, k, _w in sc.check_missing_issue(DAY))
                ok = got == tuple(expect)
                if ok:
                    passed += 1
                    print(f"  PASS {name}")
                else:
                    failed += 1
                    print(f"  FAIL {name}：期望 {expect}，实得 {got}｜{note}")
            finally:
                sc.BASE = old_base
                shutil.rmtree(tmp, ignore_errors=True)
    finally:
        sc.BASE = old_base
    print(f"\n措施 60：{passed}/{len(CASES)} 通过（含 {len([c for c in CASES if c[0].startswith('B')])} 组正向防误杀）")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
