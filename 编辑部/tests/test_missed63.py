# -*- coding: utf-8 -*-
"""措施 63 边界样本：漏发与推送失败两表互斥。

判据（纯函数 missed_exclusivity_problems）：
  · 同期同时进两表 → 报（补跑 vs 重推，处置相反）
  · 判漏发但台账有 finish-FAILED → 报（与 missed.py docstring 冲突）
  · 判推送失败但无 finish-FAILED 记录 → 报
  · 只进其中一表、与台账一致 → 不报（正向样本防误杀）

运行：python tests/test_missed63.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import selfcheck as sc

D = "2026-12-15"
M, N, E = "新闻早报", "新闻午报", "新闻晚报"
K = lambda kind: (D, kind)


def run(missed, failed, fail_map):
    return sc.missed_exclusivity_problems(missed, failed, {"fail": fail_map})


CASES = []

# ── A 故障复现（应报错） ──────────────────────────────────────
# A1 今日实况：午/晚各 2 笔 finish-FAILED，被旧判据同时塞进两表
CASES.append(("A1 今日实况·双表重叠", False,
              [K(N), K(E)], [K(N), K(E)],
              {K(N): ["12:29:59", "12:30:20"],
               K(E): ["21:00:34", "21:00:50"]}, 2))
# A2 同期刊双表但只有失败表有记录
CASES.append(("A2 双表·失败表有笔", False,
              [K(N)], [K(N)], {K(N): ["12:29:59"]}, 1))
# A3 判漏发但有失败记录（missed.py 原缺陷最小形态）
CASES.append(("A3 漏发含FAILED", False,
              [K(M)], [], {K(M): ["08:00:01"]}, 1))
# A4 推送失败表内无失败记录
CASES.append(("A4 失败表空记录", False,
              [], [K(E)], {}, 1))
# A5 三刊全错
CASES.append(("A5 三刊全重叠", False,
              [K(M), K(N), K(E)], [K(M), K(N), K(E)],
              {K(M): ["08:00:01"], K(N): ["12:30:01"],
               K(E): ["21:00:01"]}, 3))
# A6 判推送失败但台账无失败记录（形态不成立，须报）
CASES.append(("A6 失败表无据", False,
              [], [K(M)], {}, 1))

# ── B 正向防误杀（应保留，不报错） ────────────────────────────
# B1 真漏发：只有 stage、无任何 finish，只在漏发表
CASES.append(("B1 真漏发", True, [K(N)], [], {}, 0))
# B2 推送失败：2 笔 finish-FAILED，只在失败表（今日修后正确形态）
CASES.append(("B2 真推送失败", True, [], [K(N), K(E)],
              {K(N): ["12:29:59", "12:30:20"],
               K(E): ["21:00:34", "21:00:50"]}, 0))
# B3 正常发布：两表都没有
CASES.append(("B3 正常发布", True, [], [], {}, 0))
# B4 成功 finish 与 finish-FAILED 并存但已送达：不在两表
CASES.append(("B4 失败后重推成功", True, [], [], {K(M): ["08:00:01"]}, 0))
# B5 漏发表的期次在 fail_map 里没有记录但也没进失败表：真漏发保留
CASES.append(("B5 漏发无失败记录", True, [K(E)], [], {}, 0))
# B6 空输入
CASES.append(("B6 全空", True, [], [], {}, 0))
# B7 多日多刊混合，各自归位
CASES.append(("B7 多日归位", True,
              [("2026-11-25", E)], [("2026-12-14", M)],
              {("2026-12-14", M): ["08:00:09"]}, 0))
# B8 历史真漏发 11-30 午报保留
CASES.append(("B8 历史真漏发", True, [("2026-11-30", N)], [], {}, 0))

# ── C 边界 ────────────────────────────────────────────────────
CASES.append(("C1 空fail_map但双表重叠", False, [K(E)], [K(E)], None, 1))
CASES.append(("C2 None安全", True, None, None, None, 0))


def main():
    ok = 0
    for name, expect_clean, missed, failed, fail_map, expected_n in CASES:
        fail_map = fail_map if fail_map is not None else {}
        got = run(missed, failed, fail_map)
        n = len(got)
        passed = (n == expected_n)
        if passed:
            ok += 1
        print(f"{'✅' if passed else '❌'} {name}：报 {n} 项，期望 {expected_n}"
              f"{'（应保留）' if expect_clean else ''}")
        if not passed:
            for g in got:
                print(f"      · {g[0]} {g[1]}｜{g[2]}")
    print("=" * 60)
    print(f"{ok}/{len(CASES)} 通过")
    return 0 if ok == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
