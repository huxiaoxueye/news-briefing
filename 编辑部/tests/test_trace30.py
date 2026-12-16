# -*- coding: utf-8 -*-
"""措施 30 边界样本：留痕单 4.1「必采清单逐条见报核对」纳入签发门禁（2026-11-30）

背景：11-30 晚报留痕单九类全 ✅、写着"命中 9/9 类"，据此签发；
用户 21:06 指出 15 条线索漏了 9 条，含金正恩访华、杜特尔特海牙受审两条头条。
——留痕单只统计关键词被触发次数，从未核对"该采的在不在稿里"。
故第四段新增 4.1（填两个数字，不等即漏采），并纳入 check_trace 门禁。

规矩（措施 16）：新增/改动门禁判定必须跑正负向样本，只测"能拦住"不测
"会不会误拦"，等于关掉门禁冒充修好。下面 9 组成对写：既要有该拦的，
也要有该放行的。
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)

TPL = """# 留痕单 · 2026-11-30 新闻晚报

## 四、人工确认

### 4.1 必采清单逐条见报核对（2026-11-30 新增，硬要求）

| 项 | 填写 |
|---|---|
| 本窗口必采清单共 n 条 | {a} |
| 稿中已见报 n 条 | {b} |
| 未进稿的条目及理由 | {r} |

### 4.2 三项判定

| 项目 | 结论 |
|---|---|
| 必采九类判定是否有误判 | {c1} |
| 科技三线归线是否正确 | {c2} |
| 4.1 清单是否逐条核过 | {c3} |
"""

OK_C1 = "☑ 无　☐ 有（说明：______）"
OK_C2 = "☑ 正确　☐ 需调整（说明：______）"
OK_C3 = "☑ 已核（n 条见报 n 条）　☐ 未核（不得签发）"


def main():
    spec = importlib.util.spec_from_file_location("pub", os.path.join(BASE, "publish.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    orig_here = m.HERE
    src = os.path.join(BASE, "05_归档", "2026-11", "新闻晚报_2026-11-30.md")

    cases = [
        ("1 两数相等 15/15 全勾 → 放行",
         dict(a="15 条", b="15 条", r="无", c1=OK_C1, c2=OK_C2, c3=OK_C3), None),
        ("2 清单15/见报6（本期真实形态）→ 拦",
         dict(a="15 条", b="6 条", r="9 条待补", c1=OK_C1, c2=OK_C2, c3=OK_C3), "不相等"),
        ("3 两数留空 → 拦",
         dict(a="____ 条", b="____ 条", r="____（无则写「无」）",
              c1=OK_C1, c2=OK_C2, c3=OK_C3), "未填"),
        ("4 4.1 两项都没勾 → 拦",
         dict(a="15 条", b="15 条", r="无", c1=OK_C1, c2=OK_C2,
              c3="☐ 已核（n 条见报 n 条）　☐ 未核（不得签发）"), "未勾选"),
        ("5 九类勾『有』但说明栏空 → 拦",
         dict(a="15 条", b="15 条", r="无",
              c1="☐ 无　☑ 有（说明：______）", c2=OK_C2, c3=OK_C3), "未填说明"),
        ("6 见报多于清单（10/12，口径反了）→ 拦",
         dict(a="10 条", b="12 条", r="无", c1=OK_C1, c2=OK_C2, c3=OK_C3), "不相等"),
        ("7 清单0/见报0（窗口确实清淡）→ 放行",
         dict(a="0 条", b="0 条", r="无", c1=OK_C1, c2=OK_C2, c3=OK_C3), None),
        ("8 清单有未进稿条目但两数相等（已写明理由）→ 放行",
         dict(a="15 条", b="15 条", r="1 条：属 D 级源已换",
              c1=OK_C1, c2=OK_C2, c3=OK_C3), None),
        ("9 三线勾『需调整』但说明空 → 拦",
         dict(a="15 条", b="15 条", r="无", c1=OK_C1,
              c2="☐ 正确　☑ 需调整（说明：______）", c3=OK_C3), "未填说明"),
    ]

    ok = fail = 0
    for name, vals, want in cases:
        d = tempfile.mkdtemp()
        try:
            # check_trace 按 HERE/07_临时/留痕_*.md 取，故临时根下要建同名子目录
            os.makedirs(os.path.join(d, "07_临时"))
            p = os.path.join(d, "07_临时", "留痕_2026-11-30_新闻晚报.md")
            open(p, "w", encoding="utf-8").write(TPL.format(**vals))
            m.HERE = d
            r = m.check_trace(src)
        finally:
            m.HERE = orig_here
        passed = (r is None) if want is None else (r is not None and want in r)
        ok += passed
        fail += not passed
        print(("  ✓ " if passed else "  ✗ ") + name + " → " + (r or "PASS")[:62])

    print("=" * 70)
    print(f"共 {ok + fail} 组：通过 {ok}，失败 {fail}")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())