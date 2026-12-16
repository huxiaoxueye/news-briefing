#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""daybrief.py  v1.0  —— 晚报后全天总结的数据底座

背景（2026-11-28 总编辑要求）：
    每天晚报发布后做一次"全天总结＋采编学习"，持续优化效率与质量。
    但总结如果靠人临时翻文件，每次要 15 分钟找数据、5 分钟写结论——
    找数据的时间比写结论还长，这个习惯一定活不过一周。

    本脚本把"三刊产出、守时、差错、留痕、台账、复盘覆盖"六类事实
    一次性算好并打印，人只需做两件事：①看懂异常 ②写学习心得。

    脚本不写任何结论，只摆事实。结论必须由人做——这是刻意的，
    因为"今天学到什么"无法机检，硬凑就是虚假勤奋。

用法：
    python daybrief.py                 # 总结今天
    python daybrief.py 2026-11-28      # 指定日期
    python daybrief.py --json          # 机器可读

输出六节：
    一、三刊产出与守时      哪期出了、哪期没出、各晚几分钟
    二、机检结果            A/B 级各几项、C 级构成
    三、留痕与门禁          三份留痕单是否人工确认
    四、台账与措施          待落地项、台账体检结果
    五、复盘覆盖            本期是否已记复盘卡
    六、异常清单            以上各节里"需要人看一眼"的项，汇总到一处

设计原则：
    · 只读不写。总结稿由人写，脚本不代写一个字。
    · 认不出就说认不出。缺失文件一律显式标注，不静默跳过——
      静默跳过会让"没做"看起来像"正常"。
"""
import os
import re
import sys
import json
import glob
from datetime import datetime, date

HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = os.path.join(HERE, "05_归档")
TMP = os.path.join(HERE, "07_临时")
LEDGER = os.path.join(HERE, "04_模板", "04_错情台账.md")

VERSION = "v1.0"

# 三刊准点（与 publish.py check_early 保持一致）
DEADLINES = [("新闻早报", "08:00"), ("新闻午报", "12:30"), ("新闻晚报", "21:00")]

CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
          "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def find_paper(day, kind):
    """按日期找成稿，返回路径或 None。"""
    ym = day[:7]
    p = os.path.join(ARCHIVE, ym, f"{kind}_{day}.md")
    return p if os.path.isfile(p) else None


def paper_stats(path):
    """轻轻统计：字数、节数、来源标注、链接数、链接复用。不跑完整机检（慢）。"""
    t = open(path, encoding="utf-8").read()
    secs = len(re.findall(r"^##\s*[一二三四五六七八九十]+、", t, flags=re.M))
    srcs = len(re.findall(r"来源[：:]", t))
    links = re.findall(r"https?://[^\s\)\]）]+", t)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", t)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"[#*`>|\-]", "", plain)
    words = len(re.sub(r"\s", "", plain))
    # 复用最重的一条：多少条目共用同一链接。
    # 2026-11-28 发现早报有 25 个条目共用同一条"陆家嘴财经早餐"链接——
    # 机检报的是 C 级"请确认每处确为同一出处"，但读者点开"茅台分红"
    # 却看到一篇几十条的早餐汇总，这已不是"请确认"的范畴。
    worst, worst_url = 0, ""
    if links:
        from collections import Counter
        for u, c in Counter(links).most_common(1):
            worst, worst_url = c, u
    return {"节": secs, "来源": srcs, "链接": len(links),
            "唯一链接": len(set(links)), "字数": words,
            "最大复用": worst, "复用链接": worst_url}


def classify_action(action):
    """把 publish_timing.log 第三列翻成读数端能用的语义。

    【2026-12-03 新增】旧版是 if/elif 逐个比字符串，**只在写端加新状态词、
    不在读端登记，那条记录就等于不存在**。当天连撞两例：
      · `finish-FAILED`（21:00 两次，读者零收到）被读成「无发布记录」——
        把已发生的推送故障记成"从来没跑过 finish"，两者处置完全相反；
      · `finish(补推)`（11-25 21:15，真发出去了）被读成「无发布记录」——
        把成功发布记成欠发布，一欠就是 8 天没人发现。
    故改为显式分类表，并留 `unknown` 出口：不认识的词必须被报出来，
    不许静默落进"没发"或"发了"任何一边。
    """
    a = (action or "").strip()
    if a.startswith("finish-BLOCKED"):
        return "blocked"
    if a == "finish-DRY":
        return "dry"
    if a == "finish-FAILED":
        return "failed"
    if a == "finish-DUP-MANUAL":
        # 手工补记的重复推送：确已送达，但不是首次发布，不能拿来判守时。
        return "duplicate"
    if a in ("finish", "finish-FULLFLOW", "finish-DIRECT") or a.startswith("finish("):
        return "finish"
    if a.startswith("stage"):
        return "stage"
    return "unknown"


def timing_for(day):
    """从 publish_timing.log 取当日各刊各状态时刻。"""
    log = os.path.join(TMP, "publish_timing.log")
    out = {}
    if not os.path.isfile(log):
        return out
    for line in open(log, encoding="utf-8", errors="replace"):
        if not line.startswith(day):
            continue
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 3:
            continue
        ts, fname, action = parts[0], parts[1], parts[2]
        for kind, _ in DEADLINES:
            if kind in fname:
                # 初始桶必须与 classify_action 的返回集合**完全一致**。
                # 第一版这里漏了 dry／duplicate，跑历史日期当场 KeyError——
                # 与我正在修的缺陷是同一个：新增分类却漏登记一处。
                out.setdefault(kind, {k: [] for k in
                                      ("stage", "finish", "blocked",
                                       "failed", "dry", "duplicate", "unknown")})
                hhmm = ts[11:16]
                tag = classify_action(action)
                # 拦截类要保留原始 status 词（finish-BLOCKED-TRACE / -SYNC 处置不同），
                # 其余只留时刻即可。第一版一律只存 hhmm，门禁拦截因此印成「8」。
                # 【措施 58，2026-12-10】finish 额外存秒（hh:mm:ss）：
                # 写端 check_early 的容差是 **30 秒**，读端最小刻度却是 1 分钟，
                # 于是「早 18 秒」被截成「早 1 分钟」——比 ±0.5 分钟早发线还大 1 倍，
                # 必然判违规。今天午报 12:29:42 就是这样被印成「早发 1 分钟」。
                out[kind][tag].append(
                    f"{hhmm} {action}" if tag in ("blocked", "unknown")
                    else (ts[11:19] if tag == "finish" else hhmm))
    return out


def late_minutes(hhmm, deadline):
    """晚几分钟（支持 hh:mm 与 hh:mm:ss）。负数为早发。

    【措施 58，2026-12-10】原版只读 hh:mm，秒被丢掉。写端容差 30 秒、
    读端刻度 1 分钟，同一笔发布在两个端算出不同结论：
    12-10 午报 12:29:42，写端放行（早 18 秒 < 30 秒）、读端印「早发 1 分钟」。
    精度损失 3.6 倍，且方向恒定——只可能把「合规」报成「违规」。
    """
    try:
        h, m = int(hhmm[:2]), int(hhmm[3:5])
        s = int(hhmm[6:8]) if len(hhmm) >= 8 and hhmm[5:6] == ":" else 0
        dh, dm = int(deadline[:2]), int(deadline[3:5])
        return (h * 60 + m + s / 60) - (dh * 60 + dm)
    except Exception:
        return None


def _fmt_min(x):
    """把浮点分钟印成人话：整分印「N 分钟」，带零头印「N 分 M 秒」。

    【措施 58】旧版一律 `.0f` 四舍五入：24 分 43 秒印成「晚 25 分钟」，
    49 秒的零头凭空长了一分钟；18 秒的早发印成「早 1 分钟」，涨了 3.6 倍。
    四舍五入在「接近硬线」时最危险——10 分 40 秒会被印成「晚 11 分钟」，
    看上去越了线，实际还在线内。宁可多印两个字，不许让数字说谎。
    """
    if x is None:
        return "—"
    if abs(x - round(x)) < 1 / 120:
        return f"{round(x)} 分钟"
    sign = "-" if x < 0 else ""
    a = abs(x)
    return f"{sign}{int(a)} 分 {round((a - int(a)) * 60)} 秒"


def _mins(hhmm):
    try:
        return int(hhmm[:2]) * 60 + int(hhmm[3:5])
    except Exception:
        return None


def stall_minutes(ready_hhmm, deadline_hhmm, pub_hhmm, hard=10):
    """稿早就绪却空转到迟发：返回 (空转分钟, 说明)；不属此形态返回 (None, 原因)。

    【措施 57，2026-12-09】为什么要有这一项：
        12-09 早报 6746 字、10/10 节，07:34 落盘（比 08:00 准点早 26 分钟），
        站点也部署好了，然后**什么都没发生**，直到 08:22:09 才 finish，迟 22 分 9 秒。
        07:34 到 08:22 这 48 分钟里，发布日志没有任何记录——没有 stage、没有拦截、
        没有失败重试。不是稿没写完，不是门禁拦住，是**稿备好了没人推**。
        当天三处读数端都只报"晚 22 分钟"，没有一处能把这件事说出来：
        "晚 22 分钟"与"稿写到 08:20 才完"长得一模一样，而两者的处置完全相反。

        这条不是孤例。43 个可判期里，迟到 16 期，其中 4 期属这一形态
        （11-29 早报、12-01 晚报、12-02 午报、12-09 早报）——
        占迟到 25%，且**只要准点前后有人在，本来可以避免**。

    判据（全部取自日志与文件时间，不需人工口述）：
        · 稿备好时刻 ≤ 准点 → 到点时手上已有成稿
        · 发布时刻 > 准点 + hard → 确实迟了
        两条同时成立才算"空转"，空转时长 = 发布 - 准点（即本可避免的那部分）。
        稿在准点后才备好（末次 stage 晚于准点）的，属"还在改"，不是空转。
    """
    r, d, p = _mins(ready_hhmm), _mins(deadline_hhmm), _mins(pub_hhmm)
    if None in (r, d, p):
        return None, "时刻无法解析"
    if p <= d + hard:
        return None, "未迟到，不属此形态"
    if r > d:
        return None, f"稿在准点后才备好（{ready_hhmm}），属赶稿不是空转"
    # 两个数必须都给出，只给一个都会误导：
    #   p-d = 准点之后仍在等的那段（**本可避免**，是这一项的靶子）
    #   p-r = 从稿备好到读者收到的全部时间（含等准点的合理等待）
    # 12-09 早报：p-d=22、p-r=48。只说"空转 22 分钟"会让人以为
    # 稿 08:00 才备好；只说"等了 48 分钟"又像在指责等准点。
    return p - d, (f"稿 {ready_hhmm} 已备好，等准点属正常；"
                   f"但准点后仍空等 {p - d} 分钟才发布（备好至送达共 {p - r} 分钟）")


def trace_state(day, kind):
    """留痕单人工确认状态。与 publish.py check_trace 同口径。"""
    p = os.path.join(TMP, f"留痕_{day}_{kind}.md")
    if not os.path.isfile(p):
        return "缺失"
    try:
        t = open(p, encoding="utf-8").read()
    except Exception:
        return "无法读取"
    blk = re.search(r"##\s*四、人工确认(.*?)(?=\n##\s|\Z)", t, flags=re.S)
    if not blk:
        return "第四段缺失"
    seg = blk.group(1)
    # 【2026-11-30 措施 30 同步】trace.py 第四段已拆为 4.1／4.2，判定行换成新的三项。
    # 这里必须跟着改：只改生成端不改读数端，本脚本会把新格式一律判"格式坏"，
    # 而"格式坏"在异常清单里排第 2 条——等于改了流程反而天天报异常。
    # 兼容旧单：先按新三行找，找不到再退回旧三行。
    rows = ["必采九类判定是否有误判", "科技三线归线是否正确", "4.1 清单是否逐条核过"]
    if not all(re.search(r"^\s*\|[^|\n]*" + re.escape(k) + r"[^|\n]*\|", seg, flags=re.M) for k in rows):
        rows = ["必采九类判定是否有误判", "科技三线归线是否正确", "是否有漏采"]
    unchecked, unfilled = [], []
    for k in rows:
        lm = re.search(r"^\s*\|[^|\n]*" + re.escape(k) + r"[^|\n]*\|(.*)$", seg, flags=re.M)
        if not lm:
            return "格式坏"
        line = lm.group(1)
        marks = re.findall(r"☑([^☐|]*)", line)
        if not marks:
            unchecked.append(k)
        elif any("______" in s for s in marks):
            unfilled.append(k)
    if unchecked:
        return f"未确认（{len(unchecked)}/3 行未勾）"
    if unfilled:
        return f"勾了未填说明（{len(unfilled)}/3 行）"
    return "已确认"


def ledger_state():
    """台账：待落地项、伪状态、总数。"""
    if not os.path.isfile(LEDGER):
        return {"存在": False}
    t = open(LEDGER, encoding="utf-8").read()
    rows, pending, fake = [], [], []
    for line in t.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|(.+)$", line)
        if not m:
            continue
        cols = [c.strip() for c in m.group(2).strip().strip("|").split("|")]
        if len(cols) < 4:
            continue
        st = cols[-2]
        rows.append((m.group(1), cols[0][:22], st))
        if "待落地" in st:
            pending.append((m.group(1), cols[0][:22]))
        if any(b in st for b in ("待观察", "已纳入规范", "已纳入门禁")):
            fake.append((m.group(1), st))
    return {"存在": True, "总数": len(rows), "待落地": pending, "伪状态": fake}


def clock_state(day):
    """分段计时：每刊实际记了几个环节、缺哪几个（2026-12-01 新增）。

    为什么单立一节而不是只看「文件在不在」：
        11-30 总结的验收口径写的是"stageclock_2026-12-01.json 存在"。
        12-01 该文件确实存在——但 15 个时间点里只有 1 个（午报采集起点），
        四次 mark 一次没按。**"文件存在"这个口径被自己的产物骗过去了**，
        总结里就只能写"有记录"，而真相是 4/15。
        故本函数返回的不是 bool，是 (已记数, 应有数, 缺哪几个)。

    返回 {刊: {"已记": n, "应有": 5, "缺": [...], "点": {环节: "HH:MM:SS"}}}。
    """
    STAGES = ["采集", "写作", "压缩", "核查", "发布"]
    out = {}
    p = os.path.join(TMP, f"stageclock_{day}.json")
    sc = {}
    if os.path.isfile(p):
        try:
            sc = json.load(open(p, encoding="utf-8"))
        except Exception:
            sc = {}
    for kind, _ in DEADLINES:
        short = kind.replace("新闻", "")
        rec = sc.get(short) or sc.get(kind) or {}
        if not isinstance(rec, dict):
            rec = {}
        pts = {s: rec[s] for s in STAGES if isinstance(rec.get(s), str)}
        lack = [s for s in STAGES if s not in pts]
        out[short] = {"已记": len(pts), "应有": len(STAGES),
                      "缺": lack, "点": pts,
                      "返工": rec.get("返工") or []}
    return out


def clock_summary(cs):
    """一行话概括计时完成度，供异常清单与总结引用。"""
    tot = sum(v["已记"] for v in cs.values())
    cap = sum(v["应有"] for v in cs.values())
    if tot == 0:
        return f"三刊分段计时 0/{cap} 全空"
    if tot == cap:
        return f"三刊分段计时 {tot}/{cap} 齐备"
    detail = "、".join(f"{k} {v['已记']}/5" for k, v in cs.items())
    return f"三刊分段计时 {tot}/{cap} 不全（{detail}）"


def review_covered(day):
    """复盘卡里该日记录的覆盖情况（措施 51，2026-12-05 重写）。

    为什么重写（当日实况）：
        旧实现是 `re.findall(r"^\\|.*" + day, 全文)` 数行，报「✅ 已有本日记录（4 行）」。
        但 12-05 那 4 行里只有 **1 行**在指标表（晚报），另 **3 行**是三问表的
        晚报／午报／早报——两张表混在一个数里。结果：
            daybrief 第四段 → ✅ 已有本日记录（4 行）　「看起来记得很全」
            selfcheck --ontime → [A] 2 期有发布日志却无指标表行
        同一份卡、相隔两分钟的两个读数端，一个说齐、一个说缺两期。
        数字 4 还被当成「覆盖良好」的证据，实际指标表只覆盖了 1/3 期。

    与措施 49 同病不同端：49 修的是「被比对的集合没和日志全集对账」，
    本条修的是「同一个数把两张不同单位的表加在一起」。前者漏了"该有的行"，
    后者把"别处的行"充作"这里的行"。方向一致：**让缺看起来像不缺。**

    返回 dict：指标表覆盖期数／应出刊期数／三问表行数／覆盖是否完整。
    只读不写。
    """
    ym = day[:7]
    p = os.path.join(TMP, f"日复盘卡_{ym}.md")
    out = {"卡": bool(os.path.isfile(p)), "指标表期": [], "三问行": 0,
           "三问期": [], "应出刊": [], "齐": False, "缺期": [], "多记": []}
    if not out["卡"]:
        # 【措施 53】卡不在时也要给出「应记」——否则调用方分不清
        # 「今天没有任何一期该记」与「根本没读到卡」，两者处置不同。
        # 而且 key 必须齐（缺期／多记），调用方不该为缺失分支写特判。
        out["应出刊"] = _should_record(day)
        out["缺期"] = list(out["应出刊"])
        return out
    t = open(p, encoding="utf-8").read()

    # 指标表：只认「一、」节内的 `| 2026-...` 行，且首列须能识别期次。
    sec = re.search(r"##\s*一、[^\n]*\n(.*?)(?=\n##\s)", t, flags=re.S)
    if sec:
        for line in sec.group(1).splitlines():
            if not line.startswith("| " + day):
                continue
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            km = re.search(r"(早|午|晚)报", cols[0]) if cols else None
            if km:
                out["指标表期"].append(km.group(1) + "报")

    # 三问表：`## 二、` 节内的行，单独计，绝不并入上面的数。
    sec2 = re.search(r"##\s*二、[^\n]*\n(.*?)(?=\n##\s)", t, flags=re.S)
    if sec2:
        _ask = [l for l in sec2.group(1).splitlines()
                if l.startswith("| " + day)]
        out["三问行"] = len(_ask)
        # 【措施 60】行数≠期次数。同一期可能有「早报」＋「早报·补记」两行，
        # 12-12 就是 3 行覆盖 2 期，旧版拿 3 去跟应记 2 比，报「多于应记」
        # 并臆测「有未出刊期次的行」——方向恰好反了：午报零痕迹，一行都没写。
        # 按期次首列去重后再比，才不会把补记当成多记。
        _periods = set()
        for _l in _ask:
            _cols = [c.strip() for c in _l.strip().strip("|").split("|")]
            # 首列是日期，第二列才是刊别——直接按 split 下标 1 取会拿到
            # 行首竖线外的空串，于是所有行都被判成「无刊别」，三问覆盖 0 期。
            _km = re.search(r"(早|午|晚)报", _cols[1]) if len(_cols) > 1 else None
            if _km:
                _periods.add(_km.group(1) + "报")
        out["三问期"] = sorted(_periods)

    # 应出刊：当日「应当有一条记录」的刊别全集（措施 53，2026-12-06 重写）。
    # 旧口径是「日志里出现过 finish 的刊别」——**推送失败的那一期从分母里
    # 整个消失**。12-06 晚报 21:00 两次 finish-FAILED、读者零收到，
    # 它不是"没出刊"，它是"出了、没送到"，恰恰最该有一行记录；
    # 却因为没成功 finish 而掉出分母，而指标表里写着它 → 比值 2/1，还判 ✅。
    # 分子大于分母这种数不可能成立，脚本却把它当"齐"印了出来。
    # 与措施 49／51 同病第三端：那两次是"让缺看起来像不缺"，
    # 这次是**把分母缩到分子那么大，于是缺什么都不会被算出来**。
    out["应出刊"] = _should_record(day)

    out["缺期"] = [k for k in out["应出刊"] if k not in out["指标表期"]]
    # 结构守卫：分子不许大于分母。真出现了，说明两边的"应出刊"口径不一致，
    # 一律报出来，不许判齐——2/1 这种数一旦能通过，比值就失去意义。
    out["多记"] = [k for k in out["指标表期"] if k not in out["应出刊"]]
    out["齐"] = bool(out["应出刊"]) and not out["缺期"] and not out["多记"]
    return out


# 哪些日志动作算「这一期确实在生产」。dry 不算：--dry-run 是验证动作，
# 措施 31 已因它造出过假 finish；其余（stage／拦截／失败／补推）都算，
# 因为它们都证明"有人在这一期上干了活"，只是没送到读者手里。
PRODUCED = ("stage", "blocked", "failed", "duplicate", "finish", "unknown")


def _should_record(day):
    """当日应当有一条复盘记录的刊别全集（措施 53）。

    两个来源取并集，任一命中即算「该记」：
      ① 归档里存在该期成稿——稿子都出来了，指标表就该有它一行；
      ② 当日日志里有该刊的任何生产动作（不限成功）。
    旧口径只用「成功 finish」，于是推送失败的一期在检查里不存在。
    """
    out = []
    for kind, _ in DEADLINES:
        # kind 是「新闻早报」，指标表首列写的是「早报」——两套叫法必须在
        # 这里归一，否则分子分母各说各话，缺期永远报成满盘皆缺。
        short = kind.replace("新闻", "")
        if find_paper(day, kind):
            out.append(short)
    log = os.path.join(TMP, "publish_timing.log")
    if os.path.isfile(log):
        for line in open(log, encoding="utf-8", errors="replace"):
            q = line.rstrip("\n").split("\t")
            if len(q) < 3:
                continue
            if classify_action(q[2]) not in PRODUCED:
                continue
            # 期次日期取自**文件名**，不取时间戳：补推的时间戳可能是次日，
            # 而这一笔仍属于前一日那一期。用 q[0] 判日会把跨日补推漏掉，
            # 与措施 34 的「跨日判定须排在算术闸门之前」是同一个陷阱。
            m = re.search(r"新闻(早|午|晚)报_" + re.escape(day) + r"\.md", q[1])
            if m and (m.group(1) + "报") not in out:
                out.append(m.group(1) + "报")
    return out


def collect(day):
    d = {"日期": day, "刊": {}, "台账": ledger_state()}
    tim = timing_for(day)
    for kind, dl in DEADLINES:
        rec = {"准点": dl, "成稿": None, "守时": None,
               "留痕": trace_state(day, kind)}
        p = find_paper(day, kind)
        if p:
            rec.update(paper_stats(p))
            rec["成稿"] = os.path.basename(p)
            rec["落盘"] = datetime.fromtimestamp(os.path.getmtime(p)).strftime("%H:%M")
        t = tim.get(kind, {})
        rec["stage次数"] = len(t.get("stage", []))
        rec["被拦"] = t.get("blocked", [])
        rec["失败"] = t.get("failed", [])
        rec["未识别"] = t.get("unknown", [])
        if t.get("finish"):
            last = t["finish"][-1]
            rec["发布"] = last
            rec["守时"] = late_minutes(last, dl)
            # 【措施 57】末次 stage 早于准点、却在准点后迟发 → 空转。
            # 需要「发布前最后一笔 stage」而不是全部 stage 的最大值：
            # 迟发后重推也会写 stage，取最大值会把补推误算成"稿还在改"。
            pre = [s for s in t.get("stage", [])
                   if _mins(s[:5]) is not None and _mins(s[:5]) <= _mins(last[:5])]
            laststage = max(pre) if pre else None
            if laststage:
                rec["空转"], rec["空转说明"] = stall_minutes(
                    laststage[:5], dl, last[:5])
        else:
            rec["发布"] = None
        d["刊"][kind] = rec
    d["复盘卡"] = review_covered(day)
    d["clock"] = clock_state(day)
    return d


def render(d):
    day = d["日期"]
    print(f"daybrief.py {VERSION}　{day}")
    try:
        wd = datetime.strptime(day, "%Y-%m-%d").strftime("%A")
    except Exception:
        wd = ""
    print("=" * 68)

    # 一、产出与守时
    print("\n【一、三刊产出与守时】")
    miss, late, early, reuse = [], [], [], []
    stall = []
    for kind, _ in DEADLINES:
        r = d["刊"][kind]
        if not r["成稿"]:
            print(f"  {kind}　✗ 未出刊")
            miss.append(kind)
            continue
        s = (f"  {kind}　{r['字数']} 字｜{r['节']}/10 节｜来源 {r['来源']}"
             f"｜链接 {r['链接']}（唯一 {r['唯一链接']}）")
        if r.get("最大复用", 0) >= 5:
            s += f"　⚠ 单链复用 {r['最大复用']} 处"
            reuse.append((kind, r["最大复用"], r["复用链接"]))
        print(s)
        tail = f"　　　　　落盘 {r['落盘']}"
        if r["发布"]:
            delta = r["守时"]
            # 【措施 58】早发一律印到秒，不折算成「N 分钟」。
            # 早发 18 秒印成「早发 1 分钟」，读者会以为抢跑一整分钟，
            # 于是下一次把起手时刻推后 1 分钟——多等了 42 秒，白等。
            if delta is None:
                tag = ""
            elif delta > 10:
                tag = f"　⚠ 晚 {_fmt_min(delta)}"
                late.append((kind, delta))
            elif delta < -0.5:
                tag = f"　⚠ 早发 {abs(delta) * 60:.0f} 秒"
                early.append((kind, -delta))
            else:
                tag = "　✅ 准时"
            tail += f"｜发布 {r['发布']}{tag}"
            # 【措施 57】迟到要分清是「没写完」还是「写完了没发」。
            # 两者在「晚 N 分钟」里长得一样，处置却相反：前者补人补流程，
            # 后者只需要在准点那一刻有人按一下。
            if r.get("空转"):
                tail += f"　⏳ 空转 {r['空转']} 分钟（{r['空转说明']}）"
                stall.append((kind, r["空转"], r["空转说明"]))
        elif r.get("失败"):
            # 推了、没送达。与"没跑 finish"分开说，处置相反。
            tail += (f"｜⚠ 推送失败 {len(r['失败'])} 次（最近 {r['失败'][-1]}），"
                     f"读者未收到")
        else:
            tail += "｜⚠ 无发布记录"
        print(tail)
        if r.get("被拦"):
            print(f"　　　　　门禁拦截 {len(r['被拦'])} 次：{r['被拦'][0][:40]}")

    # 二、留痕
    print("\n【二、留痕单人工确认】")
    bad_trace = []
    for kind, _ in DEADLINES:
        st = d["刊"][kind]["留痕"]
        mark = "✅" if st == "已确认" else ("—" if st == "缺失" and not d["刊"][kind]["成稿"] else "⚠")
        if mark == "⚠":
            bad_trace.append((kind, st))
        print(f"  {mark} {kind}　{st}")

    # 二之二、分段计时（v1.1，2026-11-28）
    # 为什么插在这里：第一份全天总结的第二节「耗时对比」整节空白，
    # 三刊全写"未记录"——因为没人记，也没有地方记。本节只做一件事：
    # 把 stageclock.py 记下的时间点算成分钟数摆出来。缺段如实写"未记录"，
    # 不估算（估出来的数比没有还坏，因为它看起来像真的）。
    print("\n【二之二、分段计时】")
    STAGES = ["采集", "写作", "压缩", "核查", "发布"]
    cs = d["clock"]
    print(f"  完成度：{clock_summary(cs)}")
    if not any(v["已记"] for v in cs.values()):
        print("  ⚠ 今日无分段记录——起草时应按 `stageclock.py start 早报`")
        print("    没有分段计时，「最慢的一环」只能靠回忆，回忆一定偏。")
    else:
        # 【2026-12-01 修正】旧版用 f"{已记}/5 齐不齐"只在心里算，且「文件在、
        # 只有 start」时照样逐刊打印，读的人容易当成"有记录"。现在每刊先报
        # 已记/应有，缺的环节点名，并把「只有起点、零 mark」单独标出来——
        # 这正是当日实况：15 个点只有 1 个，四次 mark 一次没按。
        for kind, _ in DEADLINES:
            short = kind.replace("新闻", "")
            v = cs[short]
            rec = v["点"]
            if not rec:
                print(f"  {kind}　未记录（0/5）")
                continue
            segs = []
            for i, s in enumerate(STAGES):
                if s not in rec:
                    continue
                nxt = next((rec[x] for x in STAGES[i + 1:] if x in rec), None)
                segs.append(f"{s} {rec[s]}→{nxt or '…'}")
            line = f"  {kind}　{v['已记']}/5　" + "｜".join(segs)
            if v["缺"]:
                line += f"　⚠ 缺：{'、'.join(v['缺'])}"
            print(line)
            if v["已记"] == 1 and "采集" in rec:
                print("　　　　　⚠ 只有起点、零 mark：分段计时等于没做，"
                      "「最慢的一环」仍不可判")
            if v["返工"]:
                print(f"　　　　　返工 {len(v['返工'])} 次：{'、'.join(v['返工'])}")

    # 三、台账
    L = d["台账"]
    print("\n【三、错情台账】")
    if not L.get("存在"):
        print("  ⚠ 台账文件不存在")
    else:
        print(f"  措施 {L['总数']} 条｜待落地 {len(L['待落地'])}｜伪状态 {len(L['伪状态'])}")
        for no, name in L["待落地"]:
            print(f"    待落地 #{no} {name}")
        for no, st in L["伪状态"]:
            print(f"    ⚠ 伪状态 #{no} 「{st}」")

    # 四、复盘覆盖
    print("\n【四、复盘卡】")
    rc = d["复盘卡"]
    # 【措施 51】指标表与三问表分开报。旧版合成一个数印「已有本日记录（4 行）」，
    # 4 行里 3 行来自三问表，指标表其实只覆盖 1/3 期——把"别处的行"充作
    # "这里的行"，与自检端的「缺 2 期」当场打架。
    if not rc["卡"]:
        print("  ⚠ 复盘卡文件不存在——日复盘三问是每日必做项")
    else:
        n_ind = len(rc["指标表期"])
        # 【措施 60】三问按「期次」判覆盖，不按行数。「早报」＋「早报·补记」
        # 是同一个期次的两行，不是两期；拿行数跟期次数比会得到 3>2 的假警报。
        n_ask = len(rc["三问期"])
        n_lines = rc["三问行"]
        n_should = len(rc["应出刊"])
        if rc.get("多记"):
            print(f"  ⚠ 指标表有 {len(rc['多记'])} 期不该记："
                  f"{'、'.join(rc['多记'])}（当日无成稿也无日志）")
        if rc["缺期"]:
            print(f"  ⚠ 指标表缺 {len(rc['缺期'])} 期："
                  f"{'、'.join(rc['缺期'])}（已记 {'、'.join(rc['指标表期']) or '无'}）")
        elif rc["应出刊"]:
            print(f"  ✅ 指标表 {n_ind}/{n_should} 期齐"
                  f"（{'、'.join(rc['指标表期'])}）")
            # 【措施 53】「期齐」只是说该记的都记了，不等于三刊都出了。
            # 12-06 指标表 2/2、三问 2/2，读起来像"一切正常"，
            # 而当天午报根本没出刊。同一个「齐」字被用来表达两件事，
            # 正是本日教训的延伸——故这里必须把分母是几明确印出来。
            if n_should < len(DEADLINES):
                _abs = [k.replace("新闻", "") for k, _ in DEADLINES]
                _gone = [k for k in _abs if k not in rc["应出刊"]]
                print(f"     （分母只有 {n_should} 刊：{'、'.join(_gone)} 当日"
                      f"既无成稿也无日志，「齐」不含它们）")
        else:
            print(f"  ⚠ 指标表本日无行（当日既无成稿也无日志）")
        # 【措施 53】三问行数的分母也是「应出刊」，不是写死 3。
        # 午报未出刊的日子，凑第 3 行就是编——而"不足 3 刊"这句警告
        # 会逼着人去凑，正是本日要修的那个病的第四端：分母写死，
        # 于是不存在的期次变成了必须补齐的缺口。
        _tail = f"（{n_lines} 行，按期次去重）" if n_lines != n_ask else ""
        if n_ask < n_should:
            print(f"  三问记录 {n_ask} 期{_tail}　⚠ 应记 {n_should} 期，缺 "
                  f"{n_should - n_ask} 期：{'、'.join(k for k in rc['应出刊'] if k not in rc['三问期'])}")
        elif n_ask > n_should:
            _extra = [k for k in rc["三问期"] if k not in rc["应出刊"]]
            print(f"  三问记录 {n_ask} 期{_tail}　· 应记 {n_should} 期；"
                  f"另有 {'、'.join(_extra) or '补记行'}，不判缺")
        else:
            print(f"  三问记录 {n_ask} 期{_tail}　✅ 与应记期次一致")

    # 五、异常汇总
    print("\n【五、异常清单（需要人看一眼的）】")
    ab = []
    for k in miss:
        ab.append(f"{k} 未出刊")
    for k, v in late:
        ab.append(f"{k} 晚 {_fmt_min(v)}发布")
    # 【措施 57】迟发要标注形态。「稿早就绪却空转」与「稿还在改」都印成
    # 「晚 N 分钟」，但前者只要准点那一刻按一下就能避免，后者要加人或减活。
    for k, v, why in stall:
        ab.append(f"{k} 属「稿早就绪、空转未发」：{why}"
                  f"——不是稿没写完，是准点没人推")
    for k, v in early:
        # 【措施 58】早发按秒印。30 秒以内属写端容差内放行，不构成「抢跑」，
        # 但仍要报出来——它是「纪律项」而不是「闸门项」，人得看见才能改。
        if v * 60 < 30:
            ab.append(f"{k} 早发 {v * 60:.0f} 秒（在写端 30 秒容差内，属纪律项："
                      f"「不早发」是承诺，不靠闸门兜底）")
        else:
            ab.append(f"{k} 早发 {v * 60:.0f} 秒（违「不早发」，已越写端容差）")
    for k, v in bad_trace:
        ab.append(f"{k} 留痕{v}")
    for k, c, u in reuse:
        ab.append(f"{k} 单条链接被 {c} 个条目共用——读者点开某条会看到另一篇"
                  f"（{u[:52]}）")
    for k in DEADLINES:
        kind = k[0]
        r = d["刊"][kind]
        if r["成稿"] and not r["发布"]:
            if r.get("失败"):
                ab.append(f"{kind} 推送失败 {len(r['失败'])} 次、读者零收到"
                          f"（{r['失败'][-1]}），站点已上线但消息未送达")
            else:
                ab.append(f"{kind} 有稿未发布")
    if not rc["卡"]:
        ab.append("复盘卡文件不存在——日复盘三问是每日必做项")
    elif rc["缺期"]:
        ab.append(f"复盘卡指标表缺 {'、'.join(rc['缺期'])}"
                  f"——与 selfcheck --ontime 的缺行段同源，补行前先补这里")
    elif rc.get("多记"):
        ab.append(f"复盘卡指标表多记 {'、'.join(rc['多记'])}"
                  f"——当日这两期既无成稿也无日志，行是从别处挪来的？")
    elif rc["三问行"] < len(rc["应出刊"]):
        ab.append(f"复盘卡三问记录仅 {rc['三问行']} 行"
                  f"（当日应记 {len(rc['应出刊'])} 期："
                  f"{'、'.join(rc['应出刊']) or '无'}）")
    # 【2026-12-03 新增】日志里出现读数端不认识的 status，必须当场报。
    # 当天两处漏读（finish-FAILED、finish(补推)）共同点就是"写端加了词、
    # 读端没登记"，而漏读的方向每次都是把真事实读成更轻的那个。
    for k in DEADLINES:
        kind = k[0]
        for u in d["刊"][kind].get("未识别", []):
            ab.append(f"{kind} 台账有未识别的发布状态「{u}」——"
                      f"读数端不认识就会当成没发生，须登记 classify_action()")
    # 【2026-12-01 新增】分段计时不全必须进异常清单。
    # 旧版只在本节里印"缺：写作、压缩…"，异常清单里没有这一条，
    # 于是总结段二可以写"有记录"而没人被追。列入清单后，当天必须给交代。
    cs = d["clock"]
    if any(v["已记"] < v["应有"] for v in cs.values()):
        ab.append(f"分段计时不全：{clock_summary(cs)}"
                  f"——「最慢的一环」不可判，须在段二如实写未记录")
    if L.get("伪状态"):
        ab.append(f"台账有 {len(L['伪状态'])} 处伪状态（跑 --audit 看详情）")
    # 【2026-12-04 新增 措施 35】历史漏发必须进异常清单。
    # 背景：11-25 晚报、11-30 午报都是"有 stage、无 finish"，读者零收到，
    # 但两者都不是在当天被发现的——`--status` 只查当天这一刊，
    # 查不到"上周有一刊我压根没发"。漏发的特点就是**隔天才想得起来**，
    # 所以必须有一个跨日期的视角天天出现在眼前。
    # 只报"未补救"的：已经补发过的刊次不再重复提醒，否则天天报警会被无视。
    try:
        import subprocess
        r = subprocess.run(
            [sys.executable, os.path.join(HERE, "missed.py"), "--quiet"],
            capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            # 【措施 53】漏发与推送失败是两类事，处置相反（补跑／重推），
            # 不能数成一个数。旧版 `stdout.count("·")` 把两类「·」一起数，
            # 今天印出「历史漏发 4 刊」，而真实是 3 刊漏发＋1 刊推送失败。
            # 又一个「把两张不同单位的表加成同一个数」（与措施 51 同病），
            # 故改为按段落分别计数，两个数各自带自己的处置。
            out = r.stdout
            n_miss = n_fail = 0
            m1 = re.search(r"漏发\s*(\d+)\s*刊", out)
            m2 = re.search(r"推送失败且未补救\s*(\d+)\s*刊", out)
            if m1:
                n_miss = int(m1.group(1))
            if m2:
                n_fail = int(m2.group(1))
            if n_miss:
                ab.append(f"历史漏发 {n_miss} 刊未补救（跑 python missed.py 看详情）"
                          f"——页面渲染过但读者零收到")
            if n_fail:
                ab.append(f"另有 {n_fail} 刊推送失败且未补救"
                          f"——与漏发不同，属通道问题，确认会话后重推")
    except Exception:
        pass
    if ab:
        for i, x in enumerate(ab, 1):
            print(f"  {i}. {x}")
    else:
        print("  ✅ 无异常")
    print()
    return ab


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    day = args[0] if args else date.today().strftime("%Y-%m-%d")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", day):
        print(f"日期格式须为 YYYY-MM-DD：{day}")
        return 2
    d = collect(day)
    if as_json:
        print(json.dumps(d, ensure_ascii=False, indent=2, default=str))
        return 0
    ab = render(d)
    return 0 if not ab else 1


if __name__ == "__main__":
    sys.exit(main())