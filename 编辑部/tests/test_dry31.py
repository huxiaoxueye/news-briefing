#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
措施 31 边界样本：--dry-run 不得被当作发布（finish-DRY 不计准时率）
=====================================================================

背景：11-30 验证 --sync 门禁时，在真实晚报上跑 `--finish --dry-run`，
      日志留下三笔与真实发布无法区分的 `finish`，daybrief 据此报
      "晚 35 分钟"——**验证动作污染了数据底座，还生成了一个不存在的事实**。

被测点：
  A 组  publish.py     —— dry 时写 finish-DRY，非 dry 时写 finish（源码级）
  B 组  daybrief.py    —— 解析时 21:35 那三笔不得成为"发布时刻"
  C 组  selfcheck.py   —— --ontime 只认 finish，finish-DRY 不计入

每组都含"应保留"正向样本：真实 finish 必须仍被识别为发布，
否则等于关掉准时率统计冒充修好。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
ok = fail = 0
CASE = 0


def check(name, cond, detail=""):
    global ok, fail, CASE
    CASE += 1
    if cond:
        ok += 1
        print(f"  ✅ {CASE:02d} {name}")
    else:
        fail += 1
        print(f"  ❌ {CASE:02d} {name}　{detail}")


# ---------- A 组：publish.py 源码 ----------
print("\n【A 组】publish.py：dry 不得记 finish")
src = open(os.path.join(HERE, "publish.py"), encoding="utf-8").read()

# 1 dry 分支存在且写 finish-DRY
check("dry 分支写 finish-DRY",
      re.search(r"if dry:\s*\n\s*log_timing\(.*?finish-DRY", src, flags=re.S) is not None)

# 2 真实 finish 仍写 finish（正向：不得把真发布也降级）
check("非 dry 仍记 finish（应保留）",
      re.search(r'log_timing\(f"\{datetime\.now\(\):%Y-%m-%d %H:%M:%S\}\\t\{os\.path\.basename\(src\)\}\\tfinish\\t', src) is not None)

# 3 dry 分支写完后 return，不会两条都写
m = re.search(r"if dry:\s*\n\s*log_timing\(.*?finish-DRY.*?return 0", src, flags=re.S)
check("dry 分支写完后 return，不落两条", m is not None)

# 4 dry 分支位于 do_push 之后（推送那步本身已由 push_card --dry-run 挡住）
i_push = src.find("if not do_push(src, url, py, dry)")
# 2026-12-02 修：原取 finish-DRY 的**首次**出现位置，但 status_report()
# 在文件前部就引用了该字面量，导致"0 < i_push < i_dry"必然为假——
# 测的是一个与判据无关的巧合。改为只取 do_push 之后的第一处。
i_dry = src.find("finish-DRY", i_push)
check("dry 判定在推送之后（顺序正确）", 0 < i_push < i_dry)

# ---------- B 组：daybrief 解析 ----------
print("\n【B 组】daybrief.py：finish-DRY 不得成为发布时刻")

SAMPLE = """2026-11-30 20:51:31\t新闻晚报_2026-11-30.md\tstage\t5.5s\thttps://x/
2026-11-30 21:24:43\t新闻晚报_2026-11-30.md\tfinish\t1.1s\thttps://x/
2026-11-30 21:35:34\t新闻晚报_2026-11-30.md\tfinish-DRY\t0.6s\thttps://x/
2026-11-30 21:35:39\t新闻晚报_2026-11-30.md\tfinish-DRY\t0.5s\thttps://x/
2026-11-30 21:35:46\t新闻晚报_2026-11-30.md\tfinish-BLOCKED-SYNC\t0s\t页面与成稿条目数不一致
2026-11-30 21:35:54\t新闻晚报_2026-11-30.md\tfinish-DRY\t0.6s\thttps://x/
"""


def run_daybrief(log_text, with_paper=True):
    """把样例日志塞进 daybrief 同目录的临时副本环境里跑。

    with_paper=True 时造一份最简成稿，否则 daybrief 会先判「未出刊」，
    根本走不到读发布记录那一步（首版样本就是栽在这，6 组全失败）。
    """
    d = tempfile.mkdtemp()
    try:
        for f in ("daybrief.py",):
            shutil.copy(os.path.join(HERE, f), d)
        os.makedirs(os.path.join(d, "07_临时"), exist_ok=True)
        open(os.path.join(d, "07_临时", "publish_timing.log"), "w", encoding="utf-8").write(log_text)
        if with_paper:
            ym = "05_归档/" + "2026-11"
            os.makedirs(os.path.join(d, ym), exist_ok=True)
            for kind in ("新闻早报", "新闻午报", "新闻晚报"):
                open(os.path.join(d, ym, f"{kind}_2026-11-30.md"), "w", encoding="utf-8").write(
                    "# 稿\n\n## 一、要闻\n\n- 来源：新华社（https://x/1）\n")
        # 2026-12-02 修：daybrief 不带日期参数时取「今天」，而样本日志与造稿
        # 固定写 2026-11-30。过了 11-30 样本就全部「未出刊」，12 组里 5 组
        # 静默失真（表现不是报错，是"报了个别的"）。显式传日期对齐样本。
        r = subprocess.run([PY, os.path.join(d, "daybrief.py"), "2026-11-30"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        return r.stdout + r.stderr
    finally:
        shutil.rmtree(d, ignore_errors=True)


out = run_daybrief(SAMPLE)
# 5 不得报 21:35（那是 dry-run 时刻）
# 2026-12-02 修：不能断言"全文无 21:35"——「落盘」列取的是文件 mtime，
# 造出来的假稿 mtime 就是此刻，跑的时间恰逢 21:35 就会假阳性。
# 只取「发布 HH:MM」这一字段判断，与判据对齐——不能整行取，
# 因为同一行里既有「落盘 21:35」也有「发布 21:24」。
import re as _re
pub_times = _re.findall(r"发布 (\d{2}:\d{2})", out)
check("发布时刻取 21:24 而非 21:35",
      "21:24" in pub_times and "21:35" not in pub_times,
      [f"提取到的发布时刻：{pub_times}"])

# 6 晚 24 分钟（相对 21:00），不是 35 分钟
#    【措施 58，2026-12-10】断言随之收紧：旧版只要求出现「晚 24 分钟」，
#    而渲染的 `.0f` 四舍五入恰好把 24 分 43 秒印成「晚 25 分钟」也在别的组放过。
#    现改为「24 分」开头且必须是 24（不是 25），并把秒数一并要求——
#    24 分 43 秒的零头不许被抹掉，也不许被进位成 25。
_late = [l for l in out.split("\n") if "晚" in l and "新闻晚报" in l]
check("晚 24 分 43 秒而非 35 分钟（且不许进位成 25 分）",
      any("晚 24 分 43 秒" in l for l in _late)
      and not any("晚 25 分" in l for l in _late),
      _late)

# 7 正向：真实 finish 仍被识别为「有发布记录」
#    注意不能断言"全文无「无发布记录」"——样例里早报／午报本就没有 finish，
#    它们报"无发布记录"是对的。只看晚报那一行。
wan = [l for l in out.split("\n") if "新闻晚报" in l and "字" in l]
wan_block = "\n".join(out.split("\n")[out.split("\n").index(wan[0]):][:3]) if wan else ""
check("真实 finish 仍算已发布（应保留）", "无发布记录" not in wan_block, wan_block)

# 8 正向：只有 stage 没有 finish 时仍报「无发布记录」
out2 = run_daybrief("2026-11-30 12:25:46\t新闻午报_2026-11-30.md\tstage\t3.6s\thttps://x/\n")
check("只有 stage 仍报无发布记录（应保留）", "无发布记录" in out2,
      out2.split("\n")[0:8])

# 9 正向：finish-BLOCKED 不得被当成发布
out3 = run_daybrief(
    "2026-11-30 20:35:32\t新闻晚报_2026-11-30.md\tfinish-BLOCKED\t0s\t早发 24 分钟\n")
check("finish-BLOCKED 不算发布（应保留）", "无发布记录" in out3 or "21" not in out3,
      out3.split("\n")[0:10])

# 10 全 dry 时不得凭空造出发布时刻
out4 = run_daybrief(
    "2026-11-30 21:35:34\t新闻晚报_2026-11-30.md\tfinish-DRY\t0s\tDRY RUN\n")
check("仅 finish-DRY 时视为无发布", "无发布记录" in out4, out4.split("\n")[0:10])

# ---------- C 组：selfcheck --ontime ----------
print("\n【C 组】selfcheck.py --ontime：只认 finish")
sc = open(os.path.join(HERE, "selfcheck.py"), encoding="utf-8").read()
i = sc.find('if len(p) < 3 or p[2] != "finish":')
seg = sc[max(0, i - 500):i + 120]
# 11 仍是精确等于 finish（不是 startswith），finish-DRY 自动排除
check("判据为精确等于 finish", 'p[2] != "finish"' in sc)
# 12 有注释说明为何排除
check("已注明排除 finish-DRY 的原因", "finish-DRY" in seg, seg[-200:])

# ---------- 汇总 ----------
print(f"\n{'='*60}\n通过 {ok} 组　失败 {fail} 组　共 {CASE} 组")
sys.exit(0 if fail == 0 else 1)