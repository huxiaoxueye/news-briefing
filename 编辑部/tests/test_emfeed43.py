#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""措施 43 专项自检：快讯回溯缺口与静默截断（emfeed）

锁三件事，任何一件退化都必须让本测试失败：
  ① 回溯起点 = 本刊窗口起点（早报是前日 18:00，不是当日 00:00）
  ② 周一特例：回溯到上周五 21:00
  ③ 未触达起点必须告警，且缺口为正、返回码非 0

【为什么这个测试必须存在】
2026-12-04 修坑时发现：初版为"省重复采编"把早报快讯回溯起点设为当日 00:00，
而早报窗口起点是前日 18:00 —— 中间 6 小时快讯永不抓取；其中前日 21:00—24:00
连晚报也不覆盖（晚报 21:00 截稿），成为**没有任何一刊负责的盲区**。
实测该盲区内实有 2416 条快讯、108 条政策类，含央行 8000 亿买断式逆回购级别。
更危险的是：翻页页数用尽时**静默返回**，调用方会误判"这个窗口没有快讯"。

【本测试的判据来源】
全部直接引用 emfeed 的模块级常量与函数，不在测试内重写一份判据。
（draftcheck 与 test_emfeed42 两次踩过"测试自己抄一份判据"的坑：
 抄一份就会漂移，漂移了测试还全绿。）
"""
import os
import sys
from datetime import datetime, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import emfeed  # noqa: E402

CASES = []


def check(name, cond, detail=""):
    CASES.append((name, bool(cond), detail))


# ---------------------------------------------------------------- ① 回溯起点
# 早报窗口起点应为「前日 18:00」。
# 用固定时刻而非 now()，避免测试结果随运行日期漂移。
NOW = datetime(2026, 12, 4, 7, 20)          # 周五
s = emfeed.window_since("早报", now=NOW)
want = datetime(2026, 12, 3, 18, 0)
check("早报回溯起点 = 前日 18:00",
      s == want, "实际 %s，应为 %s" % (s, want))

# 午报 / 晚报：当日窗口起点
check("午报回溯起点 = 当日 08:00",
      emfeed.window_since("午报", now=NOW) == datetime(2026, 12, 4, 8, 0))
check("晚报回溯起点 = 当日 12:30",
      emfeed.window_since("晚报", now=NOW) == datetime(2026, 12, 4, 12, 30))

# 无 kind 时不限定起点
check("未指定刊别时回溯起点为 None",
      emfeed.window_since(None, now=NOW) is None)

# ---------------------------------------------------------------- ② 周一特例
MON = datetime(2026, 12, 7, 7, 20)          # 周一
ms = emfeed.window_since("早报", now=MON)
check("周一早报回溯到上周五 21:00",
      ms == datetime(2026, 12, 4, 21, 0), "实际 %s" % ms)

# 周一必须覆盖整个周末：上周五 21:00 → 周一 08:00 ≈ 59 小时
span = (MON.replace(hour=8, minute=0, second=0, microsecond=0)
        - ms).total_seconds() / 3600
check("周一窗口跨度约 59 小时（覆盖整个周末）",
      58 <= span <= 60, "实际 %.1f 小时" % span)

# 周二不得误用周一特例
TUE = datetime(2026, 12, 8, 7, 20)
check("周二早报回溯到前日 18:00（不误用周一特例）",
      emfeed.window_since("早报", now=TUE) == datetime(2026, 12, 7, 18, 0))

# ---------------------------------------------------------------- ③ 盲区已消除
# 修复前：早报 since=当日00:00，窗口起点=前日18:00，缺口 6 小时。
w_start = (NOW - timedelta(days=1)).replace(
    hour=18, minute=0, second=0, microsecond=0)
gap = (s - w_start).total_seconds() / 3600
check("早报回溯起点与窗口起点之间无缺口",
      abs(gap) < 0.01, "缺口 %.2f 小时（修复前为 6.0）" % gap)

# 交叉验证：抓的起点与筛的窗口必须同源（window_since 与 in_window 一致），
# 否则会出现"筛得进窗口、但抓不到数据"的错配。
# 【2026-12-04 实测】这条断言第一次跑就失败，暴露真 bug：
#   07:20 跑 --kind 晚报时，窗口 12:30—21:00 尚未开始，
#   in_window 的 end 被裁成 now(07:20)，区间倒挂 → 静默返回 0 条。
#   与坑 1 同源：静默失败。故改为断言 kind_pending 明确识别该状态。
# 注意：验证"起点落在窗口内"必须用**该刊窗口内**的时刻，
# 用 07:20 去验午报/晚报等于验一个尚未开始的窗口，断言本身不成立。
for kind, t in (("早报", datetime(2026, 12, 4, 7, 20)),
                ("午报", datetime(2026, 12, 4, 11, 0)),
                ("晚报", datetime(2026, 12, 4, 20, 0))):
    ws = emfeed.window_since(kind, now=t)
    check("%s：回溯起点本身落在窗口内（筛与抓口径一致）" % kind,
          emfeed.in_window(ws, kind, now=t),
          "t=%s since=%s 却被 in_window 判为窗口外" % (t, ws))

# 窗口未开始必须被识别，不得静默返回空
check("晚报窗口未开始时 kind_pending 报 True（07:20）",
      emfeed.kind_pending("晚报", now=NOW) is True)
check("早报窗口未开始时 kind_pending 报 False（07:20，窗口已开始）",
      emfeed.kind_pending("早报", now=NOW) is False)
check("午报窗口未开始时 kind_pending 报 True（07:20）",
      emfeed.kind_pending("午报", now=NOW) is True)

# 到点后 kind_pending 必须转为 False，且起点落在窗口内
LATER = datetime(2026, 12, 4, 20, 0)
check("晚报到点后 kind_pending 报 False（20:00）",
      emfeed.kind_pending("晚报", now=LATER) is False)
ws_e = emfeed.window_since("晚报", now=LATER)
check("晚报到点后回溯起点落在窗口内",
      emfeed.in_window(ws_e, "晚报", now=LATER),
      "since=%s 被判窗口外" % ws_e)

# 窗口未开始时 in_window 必须全判 False（而非随机放行）
check("窗口未开始时 in_window 对窗口起点判 False",
      emfeed.in_window(datetime(2026, 12, 4, 12, 30), "晚报", now=NOW) is False)

# 周一特例：window_range 与 window_since 必须一致（单一来源）
MON_R = emfeed.window_range("早报", now=MON)
check("周一 window_range 起点 = window_since 起点（口径不分家）",
      MON_R[0] == emfeed.window_since("早报", now=MON),
      "range=%s since=%s" % (MON_R[0], emfeed.window_since("早报", now=MON)))

# ---------------------------------------------------------------- ④ 告警机制
# 构造一个必然翻不到的场景：since 设在很久以前、页数只给 1。
# 不发真实网络请求——用 monkeypatch 替换 http_get。
FAKE_PAGES = []


def _fake_http_get(url, referer="", timeout=25):
    """伪造快讯接口：每页 200 条，时间从新到旧，跨度固定。"""
    idx = len(FAKE_PAGES)
    FAKE_PAGES.append(idx)
    items = []
    base = datetime(2026, 12, 4, 11, 0)
    for i in range(200):
        t = base - timedelta(minutes=20 * idx + i * 0.1)
        items.append({
            "code": "c%d_%d" % (idx, i),
            "showTime": t.strftime("%Y-%m-%d %H:%M:%S"),
            "title": "伪造条目 %d-%d" % (idx, i),
            "summary": "伪造摘要",
        })
    return emfeed.json.dumps({
        "data": {"fastNewsList": items,
                 "sortEnd": "fake_sortend_%d" % idx}})


def run_fake(pages, since):
    FAKE_PAGES.clear()
    orig = emfeed.http_get
    emfeed.http_get = _fake_http_get
    gaps = []
    try:
        got = emfeed.fetch_fast(size=200, since=since, pages=pages,
                                warn=lambda g, o: gaps.append((g, o)))
    finally:
        emfeed.http_get = orig
    return got, gaps


since_far = datetime(2026, 12, 4, 0, 0)

# 页数不足 → 必须告警，且缺口为正
got, gaps = run_fake(pages=2, since=since_far)
check("页数不足时必须告警（不得静默截断）",
      len(gaps) == 1, "告警 %d 条" % len(gaps))
if gaps:
    g, o = gaps[0]
    check("告警缺口为正数",
          g > 0, "实际 %.2f（负数说明符号写反）" % g)
    check("告警携带实际翻到的最旧时刻",
          isinstance(o, datetime), "实际类型 %s" % type(o).__name__)
    # 缺口应等于 since 与最旧时刻之差
    expect = abs((since_far - o).total_seconds()) / 3600
    check("告警缺口与时刻自洽",
          abs(g - expect) < 0.01, "报 %.2f，按时刻算 %.2f" % (g, expect))

# 页数充足 → 不得误报
got, gaps = run_fake(pages=40, since=since_far)
check("页数充足时不误报",
      len(gaps) == 0, "误报 %d 条" % len(gaps))

# since 早于全部数据且页数用尽 → 仍应告警（数据比窗口还新）
got, gaps = run_fake(pages=1, since=datetime(2026, 12, 1, 0, 0))
check("since 远早于数据且页数用尽时仍告警",
      len(gaps) == 1, "告警 %d 条" % len(gaps))

# since 为 None → 不告警（只取最新页，无回溯承诺）
got, gaps = run_fake(pages=1, since=None)
check("since 为 None 时不告警（无回溯承诺）",
      len(gaps) == 0, "误报 %d 条" % len(gaps))

# ---------------------------------------------------------------- ⑤ 去重优先级
# 专题视图必须排在通用快讯之前，否则政策条目会被快讯吃掉。
order = [s_["key"] for s_ in emfeed.SOURCES]
check("政策速递排在 7×24 快讯之前",
      order.index("政策") < order.index("快讯"),
      "实际顺序 %s" % order)
check("午盘播报排在 7×24 快讯之前",
      order.index("午盘") < order.index("快讯"),
      "实际顺序 %s" % order)

# dedup 实际行为：同 URL 出现在政策与快讯两源，应保留政策、标注亦见于快讯
dup = [
    {"src": "快讯", "src_name": "快讯", "title": "T", "url": "u1",
     "time": "2026-12-04 10:00:00", "level": "S"},
    {"src": "政策", "src_name": "政策", "title": "T", "url": "u1",
     "time": "2026-12-04 10:00:00", "level": "S"},
]
res = emfeed.dedup(dup)
check("去重后仅保留一条", len(res) == 1, "实际 %d 条" % len(res))
if res:
    check("去重保留高优先级源（政策）",
          res[0]["src"] == "政策", "实际 %s" % res[0]["src"])
    check("去重标注亦见于快讯（不构成独立来源）",
          res[0].get("also") == ["快讯"], "实际 %s" % res[0].get("also"))

# 反向输入顺序不应改变结果（优先级由 SOURCES 决定，不由输入顺序决定）
res2 = emfeed.dedup(list(reversed(dup)))
check("去重结果与输入顺序无关",
      len(res2) == 1 and res2[0]["src"] == "政策",
      "实际 %s" % (res2[0]["src"] if res2 else "空"))

# ---------------------------------------------------------------- ⑥ 页数上限
check("FAST_MAX_PAGES 足以覆盖早报 14 小时窗口",
      emfeed.FAST_MAX_PAGES >= 40,
      "实际 %d（实测 28 页覆盖 12.7 小时）" % emfeed.FAST_MAX_PAGES)

# ---------------------------------------------------------------- 输出
def main():
    print("=" * 70)
    print("措施 43 自检：快讯回溯缺口与静默截断（emfeed）")
    print("=" * 70)
    bad = 0
    for name, ok, detail in CASES:
        if ok:
            print("  ✅ %s" % name)
        else:
            bad += 1
            print("  ✗  %s" % name)
            if detail:
                print("      %s" % detail)
    n = len(CASES)
    print("-" * 70)
    print("共 %d 项：通过 %d，失败 %d" % (n, n - bad, bad))
    if bad:
        print("❌ 措施 43 未通过")
        return 1
    print("✅ 措施 43 全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
