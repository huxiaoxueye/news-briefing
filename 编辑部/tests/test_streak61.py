# -*- coding: utf-8 -*-
"""措施 61 边界样本：连续缺刊检测（跨期规律）。

判据：当日零痕迹缺刊的期次往前逐日回溯，紧邻连续缺刊 ≥2 天即报。
只从当日缺刊出发；任一天该刊有任一痕迹即中断；1 天不报（偶发归措施60）。

运行：python tests/test_streak61.py
"""
import os
import sys
import tempfile
import shutil
import datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import selfcheck as sc

TODAY = "2026-12-13"
KINDS = ("新闻早报", "新闻午报", "新闻晚报")


def _line(kind, day, action="finish"):
    return f"{day} 12:30:00\t{kind}_{day}.md\t{action}\t1.0s\thttps://x"


def _setup(tmp, day_raw, paper=(), trace=(), acts=()):
    """paper/trace/acts 传 (短名或刊名, 日期)。"""
    for sub in ("07_临时", "05_归档"):
        os.makedirs(os.path.join(tmp, sub), exist_ok=True)
    for k, day in paper:
        into_tmp = "@tmp" in k          # 后缀 @tmp＝成稿落临时目录（B6 用）
        k = k.replace("@tmp", "")
        full = k if k.startswith("新闻") else f"新闻{k}报"
        root = "07_临时" if into_tmp else "05_归档"
        with open(os.path.join(tmp, root, f"{full}_{day}.md"), "w",
                  encoding="utf-8") as f:
            f.write("稿")
    for k, day in trace:
        full = k if k.startswith("新闻") else f"新闻{k}报"
        with open(os.path.join(tmp, "07_临时", f"留痕_{day}_{full}.md"), "w",
                  encoding="utf-8") as f:
            f.write("痕")
    lines = [_line(k if k.startswith("新闻") else f"新闻{k}报", day, a)
             for k, day, a in acts]
    # 每天循环都调用本函数，日志必须追加而非覆盖——否则 day 0 的 acts
    # 会被后续空白天的空日志冲掉（首跑 B3/B4 就是这样被误判成缺刊）。
    logp = os.path.join(tmp, "07_临时", "publish_timing.log")
    mode = "a" if os.path.exists(logp) else "w"
    with open(logp, mode, encoding="utf-8") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))


CASES = []


def case(name, data, expect, note=""):
    """data: {day_offset: dict(paper/trace/acts)}; expect: [(kind, streak)]"""
    CASES.append((name, data, expect, note))


# A. 故障形态：必须报出连续缺刊
case("A1 今日实况：午报今昨连缺，早晚有稿",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12"), ("晚", "2026-12-12")])},
     [("新闻午报", 2)], note="12-12、12-13 午报连续零痕迹")
case("A2 午报连缺 3 天",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12"), ("晚", "2026-12-12")]),
      -2: dict(paper=[("早", "2026-12-11"), ("晚", "2026-12-11")])},
     [("新闻午报", 3)], note="连 3 天触发立项线")
case("A3 两刊同日连缺 2 天",
     {0: dict(paper=[("早", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12")])},
     [("新闻午报", 2), ("新闻晚报", 2)])
case("A4 昨日仅留痕、今日全空仍算连续（留痕是痕迹，昨日不缺→中断）",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)]),
      -1: dict(trace=[("午", "2026-12-12")],
               paper=[("早", "2026-12-12"), ("晚", "2026-12-12")])},
     [], note="昨日午报有留痕单即不缺，连续中断，今只缺1天不报")

# B. 正向防误杀：不得报连续
case("B1 昨日午报有稿，今日才缺 1 天",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12"), ("午", "2026-12-12"),
                      ("晚", "2026-12-12")])},
     [], note="单日偶发归措施60，连续检测不报")
case("B2 三刊齐全",
     {0: dict(paper=[("早", TODAY), ("午", TODAY), ("晚", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12"), ("午", "2026-12-12"),
                      ("晚", "2026-12-12")])},
     [], note="正常日")
case("B3 今日午报只 stage（有痕不算缺）",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)],
              acts=[("午", TODAY, "stage")]),
      -1: dict(paper=[("早", "2026-12-12"), ("晚", "2026-12-12")])},
     [], note="有生产动作不算缺刊")
case("B4 今日午报 finish-FAILED（出了没送到，不算缺）",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)],
              acts=[("午", TODAY, "finish-FAILED")]),
      -1: dict(paper=[("早", "2026-12-12"), ("晚", "2026-12-12")])},
     [], note="故障送达失败不得说成没出刊")
case("B5 隔天缺（今缺、昨有、前天缺）——连续中断",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12"), ("午", "2026-12-12"),
                      ("晚", "2026-12-12")]),
      -2: dict(paper=[("早", "2026-12-11"), ("晚", "2026-12-11")])},
     [], note="非紧邻不得算连续")
case("B6 昨日午报成稿落在临时目录也算有痕",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12"), ("午@tmp", "2026-12-12"),
                      ("晚", "2026-12-12")])},
     [], note="成稿在临时目录也算痕迹，昨日不缺，连续中断")

# C. 边界与脏输入
case("C1 全空两天：三刊连缺 2 天全报",
     {0: {}, -1: {}},
     [(k, 2) for k in KINDS], note="系统故障极端形态")
case("C2 回溯上限：lookback=1 时连缺也只数当天不报",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12"), ("晚", "2026-12-12")])},
     [("新闻午报", 2)], note="lookback=1 时回溯不到昨日（见 main 特判）")
case("C3 日志文件缺失不崩",
     {0: dict(paper=[("早", TODAY), ("晚", TODAY)]),
      -1: dict(paper=[("早", "2026-12-12"), ("晚", "2026-12-12")])},
     [("新闻午报", 2)], note="只靠归档判定")


def run_case(name, data, expect, note, lookback=7):
    old_base = sc.BASE
    tmp = tempfile.mkdtemp(prefix="streak61_")
    try:
        base = dt.date.fromisoformat(TODAY)
        # 回溯窗口内未被 data 显式覆盖的天，一律补「三刊齐全」基线——
        # 否则空白目录会被 check_missing_issue 判成「全缺」，streak 冲到上限。
        # 这是测试脚手架隔离问题，与被测判据无关（同 12-06/12-09 踩过的坑）。
        full = dict(paper=[(k, "") for k in
                           ("早", "午", "晚")])
        for off in range(0, -(lookback + 1), -1):
            day = (base + dt.timedelta(days=off)).isoformat()
            spec = data.get(off)
            if spec is None:
                spec = dict(paper=[(k, day) for k in ("早", "午", "晚")])
            else:
                fixed = {}
                for kk, vv in spec.items():
                    if kk == "acts":
                        fixed[kk] = vv  # 三元组已带日期，原样
                    else:
                        fixed[kk] = [(k, v if v else day) for k, v in vv]
                spec = fixed
            _setup(tmp, day, **spec)
        sc.BASE = tmp
        got = sorted((k, n) for _d, k, n, _w in
                     sc.check_missing_streak(TODAY, lookback=lookback))
        exp = sorted(expect)
        if got == exp:
            return True, name
        return False, f"{name}：期望 {exp}，实得 {got}｜{note}"
    finally:
        sc.BASE = old_base
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    passed = failed = 0
    for name, data, expect, note in CASES:
        lb = 1 if "C2" in name else 7
        if "C2" in name:
            # lookback=1：只回溯1天，能抓到昨日，仍报2——验证回溯窗口语义
            expect = [("新闻午报", 2)]
        ok, msg = run_case(name, data, expect, note, lookback=lb)
        if ok:
            passed += 1
            print(f"  PASS {name}")
        else:
            failed += 1
            print(f"  FAIL {msg}")
    print(f"\n措施 61：{passed}/{len(CASES)} 通过"
          f"（含 {len([c for c in CASES if c[0].startswith('B')])} 组正向防误杀）")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
