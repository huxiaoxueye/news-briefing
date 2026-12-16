#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
漏发巡检  missed.py  v1.0  （2026-12-04 措施 35）
================================================================
查一件事：**有没有哪一刊，页面渲染了，读者却一条没收到。**

为什么单独做一个脚本
----------------------------------------------------------------
这类事故已经发生三次，且每次都是"事后很久才发现"：

  11-25 晚报   stage 4 次，无任何 finish
  11-30 午报   stage 10 次，无任何 finish（成稿 33KB 完好）
  12-02 午报   12:03 stage，19:40 才补发 —— 读者 7 小时 37 分一无所获

三者的共同形态：台账上有 stage 行，看起来"流程跑了"，
但 finish 从未执行。而 stage 的成功信号极其响亮——
页面 200、机检全绿、链接可用——"没发"这件事却是完全静默的。

12-01 晚报已为此立过 `--status`（查当天这一刊）；
但 `--status` 是**单刊、单日**的视角，它回答不了
"历史上有没有哪一刊被我漏掉了"。漏发恰恰是隔天才想得起来的事，
所以需要一个能扫全量历史的命令。

判据（故意保守，宁可漏报不可误报）
----------------------------------------------------------------
  漏发 = 该刊当日台账里有 stage 行，但没有任何成功推送行
         （finish / finish-FULLFLOW / finish-DIRECT）

只认"stage 存在而推送缺席"这一种形态。以下情况**不算**漏发：
  · finish-BLOCKED*  门禁拦下了，这是设计在工作，不是漏发
  · finish-DRY       演练，本来就没打算发
  · finish-FAILED    推了但失败——它不是"没跑"，是"跑了没成"，
                     处置不同（重推 vs 补跑），故单独统计不混进来

用法
----------------------------------------------------------------
  python missed.py            扫全量，列出所有漏发刊次
  python missed.py --days 7   只看近 7 天
  python missed.py --quiet    只输出漏发项（无漏发时完全静默，可进 && 链）

退出码：0 = 无漏发；1 = 有漏发（可直接用于自动化守卫）
"""
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
TIMING_LOG = os.path.join(HERE, "07_临时", "publish_timing.log")
VERSION = "v1.0"

# 成功推送的台账标记。只有这些才代表"读者收到了"。
SENT = ("finish", "finish-FULLFLOW", "finish-DIRECT")
# 尝试过但没成。单独统计——它的处置是重推，不是补跑。
TRIED = ("finish-FAILED",)


def scan(days=None):
    """扫台账，返回 (漏发列表, 失败列表, 统计)。"""
    stg, sent, fail = defaultdict(list), defaultdict(list), defaultdict(list)
    if not os.path.isfile(TIMING_LOG):
        return [], [], {"n": 0}
    cutoff = None
    if days:
        cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    for ln in open(TIMING_LOG, encoding="utf-8"):
        p = ln.rstrip("\n").split("\t")
        if len(p) < 3:
            continue
        m = re.search(r"(新闻[早午晚]报)_(\d{4}-\d{2}-\d{2})", p[1])
        if not m:
            continue
        day, kind = m.group(2), m.group(1)
        if cutoff and day < cutoff:
            continue
        k = (day, kind)
        if p[2] == "stage":
            stg[k].append(p[0][11:])
        elif p[2] in SENT:
            sent[k].append(p[0][11:])
        elif p[2] in TRIED:
            fail[k].append(p[0][11:])
    # 【2026-12-15 措施 63】漏发与推送失败必须互斥。
    # 本函数 docstring 早就写明 finish-FAILED「不算漏发……处置不同（重推 vs
    # 补跑），故单独统计不混进来」，但判据 `k not in sent` 只排成功推送，
    # 没排 finish-FAILED：12-15 午报、晚报各有 2 笔 finish-FAILED、零成功
    # finish，于是同时落进漏发 4 刊与推送失败 2 刊——同一件事被数两遍，
    # 还配了相反处置（补跑 vs 重推）。按文档原意排除 fail，两表互斥。
    missed = sorted(k for k in stg if k not in sent and k not in fail)
    failed = sorted(k for k in fail if k not in sent)
    return missed, failed, {"stage": stg, "sent": sent, "fail": fail,
                            "n": len(stg)}


def main():
    args = sys.argv[1:]
    quiet = "--quiet" in args
    days = None
    for i, a in enumerate(args):
        if a == "--days" and i + 1 < len(args):
            try:
                days = int(args[i + 1])
            except ValueError:
                print(f"  ✗ --days 后须跟整数，收到：{args[i + 1]}")
                return 2
    if any(a.startswith("-") and a not in ("--quiet", "--days")
           and not a.lstrip("-").isdigit() for a in args):
        unknown = [a for a in args if a.startswith("-")
                   and a not in ("--quiet", "--days")
                   and not a.lstrip("-").isdigit()]
        print(f"  ✗ 未知参数：{'、'.join(unknown)}")
        print("    可用：--days N（只看近 N 天）／--quiet（无漏发时静默）")
        return 2

    missed, failed, st = scan(days)
    span = f"近 {days} 天" if days else "全量"

    if quiet and not missed and not failed:
        return 0

    print(f"漏发巡检  missed.py {VERSION}　范围：{span}")
    print("=" * 64)
    print(f"  扫过刊次：{st['n']} 个（台账里有 stage 行的）")

    if missed:
        print(f"\n  ✗ 漏发 {len(missed)} 刊 —— 页面渲染了，读者一条没收到：")
        for day, kind in missed:
            s = st["stage"][(day, kind)]
            print(f"    · {day} {kind}　stage {len(s)} 次（{s[0]} 起）")
        print("    → 处置：确认成稿是否还在，在则补跑 publish.py <稿> --finish")
        print("      （过期刊次须加 --force-early，并在回复中说明是补发）")
    else:
        print("\n  ✅ 无漏发：每个跑过 stage 的刊次都有成功推送记录")

    if failed:
        print(f"\n  ⚠ 推送失败且未补救 {len(failed)} 刊 —— 推了但没成，读者同样没收到：")
        for day, kind in failed:
            f = st["fail"][(day, kind)]
            print(f"    · {day} {kind}　失败 {len(f)} 次（{f[0]} 起）")
        print("    → 处置：与漏发不同，这是通道问题。确认微信会话后重推即可。")

    return 1 if (missed or failed) else 0


if __name__ == "__main__":
    sys.exit(main())
