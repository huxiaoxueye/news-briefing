#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""stageclock.py  v1.0  —— 三刊分段计时（采集／写作／压缩／核查／发布）

为什么要有这个脚本（2026-11-28 第一份全天总结暴露的缺口）：
    全天总结的第二节「三个环节耗时对比」当时整节是空的——三刊全是
    "未记录"。daybrief.py 能算「落盘到发布」的秒数（因为日志里有），
    但算不出「采集到落盘」的分钟数，因为**没人记，也没有地方记**。
    没有分段计时，"最慢的一环"只能靠回忆，回忆一定偏——人记得最清楚的
    是最后那段拉锯的压缩，忘掉前面两小时的翻找。

设计原则（与 daybrief.py 一致）：
    只记事实，不做推断。每个时间点由人手动按一次，脚本不猜"开始"在哪。

用法：
    python stageclock.py start  早报        # 开工，记采集起点
    python stageclock.py mark   早报 写作   # 采集完、开始写作
    python stageclock.py mark   早报 压缩
    python stageclock.py mark   早报 核查
    python stageclock.py mark   早报 发布   # 或由 publish.py --finish 自动补
                                           # （note_publish()，2026-12-11 起真接上）
    python stageclock.py show   早报        # 看分段
    python stageclock.py show               # 看今天全部

数据存 07_临时/stageclock_YYYY-MM-DD.json，按刊分条。

刻意不做的事：
    · 不做"少于 N 分钟不许进入下一步"这类校验——那是替人设卡，会让人
      为了过卡而瞎按，反而污染数据。
    · 不在缺段时估算——缺就是缺，写"未记录"，比编一个数强。
"""
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "07_临时")

STAGES = ["采集", "写作", "压缩", "核查", "发布"]
PAPERS = ["早报", "午报", "晚报"]


def path_for(day):
    return os.path.join(TMP, f"stageclock_{day}.json")


def load(day):
    p = path_for(day)
    if not os.path.isfile(p):
        return {}
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return {}


def save(day, data):
    os.makedirs(TMP, exist_ok=True)
    with open(path_for(day), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def now():
    return datetime.now().strftime("%H:%M:%S")


def judge_paper(name):
    for p in PAPERS:
        if p in name:
            return p
    return None


def do_start(day, paper):
    data = load(day)
    paper = judge_paper(paper) or paper
    rec = data.setdefault(paper, {})
    if "采集" in rec:
        print(f"  ⚠ {paper} 采集起点已存在（{rec['采集']}），不覆盖。")
        print("    要重来请先用 clear 清掉该刊。")
        return 0
    rec["采集"] = now()
    save(day, data)
    print(f"  ✅ {paper} 采集起点 {rec['采集']}")
    return 0


def do_mark(day, paper, stage):
    if stage not in STAGES:
        print(f"  ✗ 未知环节「{stage}」，可选：{'、'.join(STAGES)}")
        return 1
    data = load(day)
    paper = judge_paper(paper) or paper
    rec = data.setdefault(paper, {})
    if stage in rec:
        # 同一环节重复按：保留第一次，因为第一次才是"进入该环节"的真实时刻，
        # 后面的多半是回头改稿——那属于该环节内部的反复，不该重置起点。
        print(f"  ⚠ {paper} 的「{stage}」已记（{rec[stage]}），保留首次。"
              f"本次 {now()} 记为返工，不计入分段。")
        rec.setdefault("返工", []).append(f"{stage}@{now()}")
        save(day, data)
        return 0
    rec[stage] = now()
    save(day, data)
    print(f"  ✅ {paper} {stage} {rec[stage]}")
    return 0


def note_publish(day, paper, at=None):
    """由 publish.py --finish 成功后自动落「发布」点。

    【2026-12-11 新增】为什么补这个函数：
        本文件第 20 行注释从 v1.0 起就写着「或者由 publish.py --finish 自动补」，
        但 publish.py 里 `stageclock` 出现 **0 次**——承诺写在注释里，从未变成调用。
        结果是连续 15 天分段计时 0/15：人记不住按，工具又没接上，
        唯一必然发生的事件（发布成功）本可以自动留点，却一个点都没留下。

    只补「发布」一个点，**不推算**采集／写作／压缩／核查的起点：
        那四个点必须当时按，事后推算就是造数据。缺仍是缺。

    幂等：已有「发布」则保留首次，不覆盖（与 do_mark 同规则）。
    坏文件：文件存在但解析不了时**不覆盖**——损坏的计时表仍可能被人手工修回，
            自动写一遍等于把可救的内容冲掉。返回 False，由 daybrief 的 n/5 暴露。
    返回 True 表示新写入，False 表示已有或失败。
    """
    if not paper:
        return False
    try:
        p = path_for(day)
        if os.path.isfile(p):
            try:
                json.load(open(p, encoding="utf-8"))
            except Exception:
                return False  # 坏文件不覆盖，留给人工修
        data = load(day)
        p = judge_paper(paper) or paper
        rec = data.setdefault(p, {})
        if "发布" in rec:
            return False
        rec["发布"] = at or now()
        save(day, data)
        return True
    except Exception:
        # 计时是旁路，失败不能阻断发布。但也不静默——由 daybrief 的 n/5 兜底暴露。
        return False


def to_min(a, b):
    """两个 HH:MM:SS 之间的分钟数；无法计算返回 None。"""
    try:
        fmt = "%H:%M:%S"
        d1 = datetime.strptime(a, fmt)
        d2 = datetime.strptime(b, fmt)
        return round((d2 - d1).total_seconds() / 60)
    except Exception:
        return None


def show_paper(paper, rec):
    print(f"\n  {paper}")
    if not rec:
        print("    未记录")
        return
    segs = []
    for i, s in enumerate(STAGES):
        if s not in rec:
            continue
        nxt = None
        for s2 in STAGES[i + 1:]:
            if s2 in rec:
                nxt = rec[s2]
                break
        m = to_min(rec[s], nxt) if nxt else None
        segs.append((s, rec[s], nxt, m))
    last = None
    for s, t, nxt, m in segs:
        last = t
        tail = f"{nxt}　{m:>3} 分钟" if m is not None else "（尚未进入下一环节）"
        print(f"    {s:4s} {t} → {tail}")
    # 缺段提示：只提示，不补齐
    have = [s for s in STAGES if s in rec]
    lack = [s for s in STAGES if s not in rec]
    if lack and have:
        print(f"    ⚠ 未记录环节：{'、'.join(lack)}")
    total = to_min(rec.get("采集"), rec.get("发布"))
    if total is not None:
        print(f"    合计 {total} 分钟（采集起 → 发布止）")
    if rec.get("返工"):
        print(f"    返工 {len(rec['返工'])} 次：{'、'.join(rec['返工'])}")


def do_show(day, paper=None):
    data = load(day)
    print(f"stageclock　{day}")
    print("=" * 60)
    if paper:
        p = judge_paper(paper) or paper
        show_paper(p, data.get(p, {}))
    else:
        for p in PAPERS:
            show_paper(p, data.get(p, {}))
    print("\n" + "=" * 60)
    print("  提示：缺段就是缺段，不估算。要补须当时按，事后不补记。")
    return 0


def do_clear(day, paper=None):
    data = load(day)
    if paper:
        p = judge_paper(paper) or paper
        data.pop(p, None)
        print(f"  ✅ 已清 {p}")
    else:
        data = {}
        print("  ✅ 已清全部")
    save(day, data)
    return 0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    day = datetime.now().strftime("%Y-%m-%d")
    # 允许第一个参数是日期
    if args and len(args[0]) == 10 and args[0][4] == "-":
        day = args[0]
        args = args[1:]
    if not args:
        return do_show(day)
    cmd = args[0]
    rest = args[1:]
    if cmd == "start":
        if not rest:
            print("  用法：stageclock.py start 早报")
            return 1
        return do_start(day, rest[0])
    if cmd == "mark":
        if len(rest) < 2:
            print("  用法：stageclock.py mark 早报 写作")
            return 1
        return do_mark(day, rest[0], rest[1])
    if cmd == "show":
        return do_show(day, rest[0] if rest else None)
    if cmd == "clear":
        return do_clear(day, rest[0] if rest else None)
    print(f"  未知命令「{cmd}」。可用：start / mark / show / clear")
    return 1


if __name__ == "__main__":
    sys.exit(main())