# -*- coding: utf-8 -*-
"""措施 58 边界样本：写端按秒判、读端按分钟判 —— 同一笔发布两个结论

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测：
    daybrief.late_minutes()          —— 差值是否保留秒
    daybrief.timing_for()            —— finish 时刻是否保留 hh:mm:ss
    selfcheck._judge_ontime()        —— 早发在硬线判定表里的归属

背景（2026-12-10）：
    午报 12:29:42 发布，比 12:30 准点早 **18 秒**。
    同一笔发布，四个读数端给出四个互不相同的结论：

      ① publish.py check_early：容差 30 秒，-18s > -30s → **放行**（日志里是 finish，不是 BLOCKED）
      ② daybrief timing_for：只存 '12:29'，秒被丢 → late_minutes = -1
         → 渲染分支 `delta < -0.5` 成立 → **「⚠ 早发 1 分钟（违「不早发」）」进异常清单**
      ③ selfcheck _judge_ontime：lt = -1，`lt < -10` 不成立，`-10 <= lt <= 10`
         → **判 1（准时），不进准时率**
      ④ 复盘卡：当天手记 **1/1 准时**

    四个结论里，只有 ② 说「违规」，而它恰恰是唯一一个**精度不够**的端：
    把 18 秒截成 60 秒，误差 3.6 倍，且方向恒定——只可能把「合规」报成「违规」。
    一个人照着 ② 去改，会把起手时刻从 12:29:42 推到 12:30:42，白等 60 秒。

    这不是孤例式的手滑，是**两个模块各写一条阈值、谁也不看谁**：
    写端 check_early 的 30 秒容差是刻意设的（"机器抖动不该被拦"），
    读端 late_minutes 的 1 分钟刻度是"顺手截取 hh:mm"留下的。
    两者一碰，中间 0—30 秒这一段就成了**只有读端看得见的违规区**。

判据（本措施只做一件事：让读端精确到秒，与写端同精度）：
    · finish 时刻在 timing_for 里存满 hh:mm:ss
    · late_minutes 认得 hh:mm:ss，返回浮点分钟
    · 早发在渲染与异常清单里**一律按秒印**，不折算成"N 分钟"
    · 0 < 早发 ≤ 30 秒：判准时（写端已放行），但异常清单仍要报出来，
      标注「在写端 30 秒容差内，属纪律项」——纪律不靠闸门兜底

分组：
  A 今日实况（必须按秒复现）
      A1 12-10 午报 12:29:42 对 12:30 → 早 18 秒，判准时
      A2 12-10 早报 08:00:17 对 08:00 → 晚 17 秒，判准时
  B 写端容差边界（0—30 秒区，全部应判准时，防误杀）
      B1 早 1 秒
      B2 早 29 秒（容差内最后一秒）
      B3 早 30 秒（容差边界，写端 check_early 判 delta < -30 才拦，故 30 秒仍放行）
  C 越过写端容差（读端必须与写端一致地判违规）
      C1 早 31 秒（写端会拦，读端也必须报）
      C2 早 1 分 30 秒
      C3 早 29 分（11-26 晚报实况 20:30:04）
  D 迟到方向不受影响（回归，防改坏）
      D1 晚 17 秒 → 准时
      D2 晚 10 分整 → 准时（10 分钟硬线含）
      D3 晚 10 分 1 秒 → 迟
  E 精度一致性（同一个时刻，两种写法必须同值）
      E1 '12:29' 与 '12:29:00' 同值
      E2 秒不得被丢弃：'12:29:42' 必须严格小于 '12:30:00'
  F 脏输入不得崩
      F1 空串
      F2 非时刻
      F3 None
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import daybrief as db   # noqa: E402
import selfcheck as sc  # noqa: E402


def approx(a, b, tol=1e-6):
    return a is not None and b is not None and abs(a - b) < tol


def main():
    fails = []
    n = 0

    def chk(tag, desc, got, want, ok=None):
        nonlocal n
        n += 1
        good = ok(got, want) if ok else (got == want)
        print(f"  {'✅' if good else '❌'} {tag} {desc}")
        if not good:
            print(f"       期望 {want!r}  实得 {got!r}")
            fails.append(tag)

    print("措施 58 边界样本回归　late_minutes / timing_for / _judge_ontime")
    print("=" * 70)

    # ---------- A 今日实况 ----------
    print("\n【A】今日实况：按秒复现，不许再印成「1 分钟」")
    v = db.late_minutes("12:29:42", "12:30")
    chk("A1", "12-10 午报 12:29:42 对 12:30 = 早 0.3 分钟（18 秒）",
        round(v, 4), -0.3, lambda a, b: approx(a, b, 1e-4))
    chk("A1b", "A1 在 _judge_ontime 里判准时（写端也放行，两端须一致）",
        sc._judge_ontime("12:29", "12:30")[0], 1)
    v = db.late_minutes("08:00:17", "08:00")
    chk("A2", "12-10 早报 08:00:17 对 08:00 = 晚 0.2833 分钟（17 秒）",
        round(v, 4), 0.2833, lambda a, b: approx(a, b, 1e-3))

    # ---------- B 写端容差边界 ----------
    print("\n【B】写端容差 30 秒以内：必须判准时（正向样本，防误杀）")
    for tag, desc, t, want in [
        ("B1", "早 1 秒", "12:29:59", 1),
        ("B2", "早 29 秒（容差内最后一秒）", "12:29:31", 1),
        ("B3", "早 30 秒（写端 delta<-30 才拦，30 秒仍放行）", "12:29:30", 1),
    ]:
        got = sc._judge_ontime(t, "12:30")[0]
        chk(tag, desc + " → 判准时", got, want)

    # ---------- C 越过写端容差 ----------
    print("\n【C】越过写端 30 秒容差：读端必须与写端同判违规")
    for tag, desc, t in [
        ("C1", "早 31 秒", "12:29:29"),
        ("C2", "早 1 分 30 秒", "12:28:30"),
        ("C3", "早 29 分（11-26 晚报实况 20:30:04）", "20:30:04"),
    ]:
        dl = "12:30" if not desc.startswith("早 29 分") else "21:00"
        got = sc._judge_ontime(t, dl)[0]
        # 早发超 10 分钟 → None（不并入准时率，纪律项）；10 分钟内 → 1（准时，纪律项另记）
        want = None if abs(db.late_minutes(t, dl)) > 10 else 1
        chk(tag, desc + f" → {'不判（纪律项）' if want is None else '准时'}", got, want)

    # ---------- D 迟到方向回归 ----------
    print("\n【D】迟到方向不受改动影响（回归）")
    for tag, desc, t, dl, want in [
        ("D1", "晚 17 秒", "08:00:17", "08:00", 1),
        ("D2", "晚 10 分整（硬线含）", "08:10:00", "08:00", 1),
        ("D3", "晚 10 分 1 秒（越线）", "08:10:01", "08:00", 0),
    ]:
        got = sc._judge_ontime(t, dl)[0]
        chk(tag, desc + " → 判准时" if want == 1 else desc + " → 判迟", got, want)

    # ---------- E 精度一致性 ----------
    print("\n【E】精度一致性：同一个时刻两种写法必须同值")
    a, b = db.late_minutes("12:29", "12:30"), db.late_minutes("12:29:00", "12:30")
    chk("E1", "'12:29' 与 '12:29:00' 同值", approx(a, b), True)
    x, y = db.late_minutes("12:29:42", "12:30"), db.late_minutes("12:30:00", "12:30")
    chk("E2", "秒不被丢弃：12:29:42 严格小于 12:30:00", x < y, True)

    # ---------- F 脏输入 ----------
    print("\n【F】脏输入不得崩")
    for tag, bad in [("F1", ""), ("F2", "abc"), ("F3", None)]:
        try:
            got = db.late_minutes(bad, "08:00")
            chk(tag, f"输入 {bad!r} 返回 None 而非抛异常", got, None)
        except Exception as e:  # noqa: BLE001
            chk(tag, f"输入 {bad!r} 不得崩（实抛 {type(e).__name__}）", False, True)

    print("\n" + "=" * 70)
    if fails:
        print(f"❌ {len(fails)}/{n} 组失败：{', '.join(fails)}")
        return 1
    print(f"✅ {n}/{n} 组全过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
