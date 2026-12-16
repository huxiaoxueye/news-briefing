#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""trim.py  v2.0  —— 篇幅定点检查与压缩辅助

背景（2026-11-28 第二次自检发现）：
    篇幅超限是编辑部最大的时间黑洞。实测：
      · 11-27 早报：21 处超 200 字，逐条删改 8 轮、约 14 分钟
      · 11-28 午报：14 处超 200 字，3 轮、约 25 分钟
      · 单条在 200—211 字区间反复拉锯 2—5 次才压下
    根因不是"改得慢"，是**信息不完整**——每次只能看到"超了 8 字"，
    看不到"这 8 字该从哪删"，于是整条重读、整句重写、再重跑、再对不上。

v1.0 走的是"词表匹配"路线（找形容词、背景词），实测召回率不足：
    纯数据条目（如 AI 评测榜单）一个修辞词都没有，一条候选也给不出。
v2.0 改为**按句拆解**——编辑判断删什么时看的是句子，不是词。工具直接把
    条目切成句子，标出每句字数与属性（导语／数据／背景／引语／过程），
    再按"倒金字塔末句优先 + 背景句优先"给出**删哪几句正好够**的组合方案。

用法：
    python trim.py <稿件路径>              # 列出全部超限条目与删句方案
    python trim.py <稿件路径> --sec=行业     # 只看某一节
    python trim.py <稿件路径> --top=5        # 只看超得最多的 5 条
    python trim.py <稿件路径> --word         # 附带词级微调建议（v1.0 能力）
    python trim.py <稿件路径> --json         # 机器可读

设计原则：
    · 只建议、不代改。删哪句是编辑的判断，工具负责把选项摆出来。
    · 优先整句删，不做零散抠字——"删数字会触发复述核对，改一轮等于白改"
      （2026-11-27 复盘实测）。整句删掉一组数据，比抠掉几个数字安全。
    · 首句（导语）永不进推荐序列：它是这条新闻的结论，删了条目就废了。
    · 字数口径与 selfcheck.py 8k 项完全一致，否则两处对不上会二次浪费时间。
"""
import os
import re
import sys
import json

VERSION = "v2.0"

# 与 selfcheck.py 8k 项完全一致的口径
LIMIT_NORMAL, LIMIT_FOCUS = 200, 250

# ---- 词级微调层（v1.0 保留，仅作补充） ----
# 信息层级：数字越低越该先删。
TRIM_PATTERNS = [
    (1, "程度／范围副词",
     r"(?:大幅|显著|明显|持续|进一步|不断|积极|有力|扎实|全面|深入|切实|有效|稳步|"
     r"总体|基本|较为|相对|格外|尤其|极大|充分|高度)"),
    (1, "评价性修饰语",
     r"(?:重要的|关键的|核心的|重大的|历史性的|里程碑式的|前所未有的|标志性的|"
     r"具有.{2,6}意义|值得.{2,6}的是)"),
    (1, "时态垫词",
     r"(?:目前|当前|现阶段|截至目前|与此同时|同期|此外|另据了解|据悉|记者获悉)"),
    (2, "背景铺陈／沿革",
     r"(?:此前|早在|自[^，。；]{2,8}以来|回顾|长期以来|多年以来|近年来|"
     r"业内人士指出|市场人士认为|分析人士表示)[^。；]{2,30}"),
    (2, "机构履历／身份铺陈",
     r"(?:成立于\d{4}年|总部位于[^，。；]{2,10}|系[^，。；]{2,12}全资子公司|"
     r"为[^，。；]{2,12}旗下|注册资本[^，。；]{2,12})"),
    (2, "同义补充说明",
     r"[（(](?:即|也就是|换言之)[^）)]{2,30}[）)]"),
    (3, "过程描述（可改为结果）",
     r"(?:通过|经过|采取|运用|借助|依托|按照)[^，。；]{4,30}"
     r"(?:方式|手段|途径|办法|模式|机制)"),
    (3, "引语（可改转述）",
     r"[“\"][^”\"。；，]{8,50}[”\"]"),
]

# 背景／沿革类标记：句子命中即视为"可优先删"
BG_MARKS = ["此前", "早在", "自", "以来", "回顾", "长期以来", "多年以来", "近年来",
            "业内人士", "市场人士", "分析人士", "据悉", "记者获悉", "据介绍"]

# 过程描述标记
PROC_MARKS = ["通过", "经过", "采取", "运用", "借助", "依托", "按照", "致力于",
              "旨在", "着手", "推进落实"]

# 引语标记
QUOTE_RE = re.compile(r"[“\"][^”\"。；]{6,60}[”\"]")


def plain_len(it):
    """与 selfcheck.py 完全一致的正文字数口径：剔除来源标注、链接、Markdown 符号。"""
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))


def strip_source(it):
    """剥掉末尾（或任意位置）的来源标注及其后内容。"""
    m = re.search(r"[（(]\s*来源[：:]", it)
    return it[:m.start()] if m else it


def clean(it):
    """去掉链接与 Markdown 标记，留纯文本用于句级分析。"""
    s = strip_source(it)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\*\*|__|[*`>]", "", s)
    return s.strip()


def split_sentences(text):
    """按句末标点切句，保留标点。返回非空句列表。"""
    parts = re.split(r"(?<=[。！？])", text)
    return [p.strip() for p in parts if p.strip()]


def split_clauses(text):
    """单句太长时的退路：按分号／逗号切成分句。"""
    parts = re.split(r"(?<=[；;])|(?<=，)", text)
    return [p.strip() for p in parts if p.strip()]


def sent_stat(s):
    """返回 (纯文本, 字数, 数字个数, 数字占比)"""
    s = re.sub(r"\s", "", s)
    n = len(s)
    nums = re.findall(r"\d+(?:\.\d+)?", s)
    digits = sum(len(x) for x in nums)
    return s, n, len(nums), (digits / n if n else 0)


def sent_tags(s, idx, total):
    """给句子打属性标签。"""
    tags = []
    if idx == 0:
        tags.append("导语")
    _, n, ncnt, ratio = sent_stat(s)
    if ncnt >= 3 or ratio > 0.28:
        tags.append("数据")
    if any(m in s for m in BG_MARKS):
        tags.append("背景")
    if QUOTE_RE.search(s):
        tags.append("引语")
    if any(m in s for m in PROC_MARKS):
        tags.append("过程")
    if not tags:
        tags.append("叙述")
    return "/".join(tags)


def drop_score(s, idx, total):
    """分数越低越该先删。首句永不删（给超大值）。"""
    if idx == 0:
        return 99999
    # 倒金字塔：越靠后的句子越不重要
    score = (total - 1 - idx) * 100
    if any(m in s for m in BG_MARKS):
        score -= 500          # 背景句提到最前
    if QUOTE_RE.search(s):
        score -= 200          # 引语可转述，次之
    _, n, ncnt, ratio = sent_stat(s)
    if ncnt >= 4 and ratio > 0.35:
        score -= 120          # 纯数据罗列句，整句删掉比抠数字安全
    return score


def suggestions(it):
    """词级候选，按信息层级排序。返回 [(层级, 说明, 片段, 字数)]"""
    plain = clean(it)
    out = []
    for lv, label, pat in TRIM_PATTERNS:
        for m in re.finditer(pat, plain):
            frag = m.group(0)
            if len(frag) < 2:
                continue
            out.append((lv, label, frag, len(frag)))
    out.sort(key=lambda x: (x[0], -x[3]))
    return out


def brief(it, n=60):
    s = re.sub(r"\*\*|[*`]", "", it)
    return s[:n] + ("…" if len(s) > n else "")


def split_sections(body):
    out = []
    for m in re.finditer(r"^##\s*[一二三四五六七八九十]+、\s*(.+?)\s*$", body, flags=re.M):
        out.append((m.group(1).strip(), m.start()))
    return out


def find_items(body):
    """返回 [(节名, 条目原文, 正文字数, 上限, 超字数)]"""
    secs = split_sections(body)
    items = []
    for i, (name, pos) in enumerate(secs):
        cap = LIMIT_FOCUS if "特别关注" in name else LIMIT_NORMAL
        if "速览" in name:
            continue
        end = secs[i + 1][1] if i + 1 < len(secs) else len(body)
        seg = body[pos:end]
        for mm in re.finditer(r"^\s*[-*]\s+(.+)$", seg, flags=re.M):
            it = mm.group(1)
            n = plain_len(it)
            items.append((name, it, n, cap, n - cap))
    return items


def best_combo(sents, need):
    """枚举可选删句组合，找"删够 need 且删得最少"的方案。

    贪心会为补 8 字吞掉 116 字的大句——所以要枚举。句子数一般 ≤8，
    2^8=256 组合，代价可忽略。

    返回 (选中下标列表, 累计字数) 或 (None, 0)
    """
    cand = [i for i in range(len(sents)) if drop_score(sents[i], i, len(sents)) < 99999]
    if not cand:
        return None, 0
    sizes = {i: sent_stat(sents[i])[1] for i in cand}
    best, best_total = None, None
    for mask in range(1, 1 << len(cand)):
        sel = [cand[k] for k in range(len(cand)) if mask & (1 << k)]
        total = sum(sizes[i] for i in sel)
        if total < need:
            continue
        # 主目标：删得最少（超出 need 的余量最小）；次目标：优先低分句
        key = (total, sum(drop_score(sents[i], i, len(sents)) for i in sel))
        if best_total is None or key < best_total:
            best, best_total = sel, key
    return best, (best_total[0] if best_total else 0)


def lead_conflict(lead, kept_text):
    """检查删句后导语是否还成立。

    典型塌陷：导语说"四榜""三项举措""两条主线"，正文却被删剩一项。
    做法：取导语里的"N＋量词"，数该量词在删后正文里出现几次，不足则报警。

    这是**粗检**，只负责让编辑回头看一眼，不做判定。
    """
    table = {"一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6,
             "七": 7, "八": 8, "九": 9, "十": 10}
    hits = re.findall(r"([一二三四五六七八九十两]|\d{1,2})\s*(个|项|条|只|家|榜|方面|类)",
                      lead)
    if not hits:
        return None
    warns = []
    for raw, unit in hits:
        cnt = int(raw) if raw.isdigit() else table.get(raw, 0)
        # 只把 3—10 当作"分项枚举"；"66个模型"这类总量不是分项，不检
        if not (3 <= cnt <= 10):
            continue
        # "三大指数""五大举措"里的"大"是前缀，不是可复现的计量单位，
        # 已从 unit 列表剔除，否则每篇都会被误报。
        if kept_text.count(unit) < cnt:
            warns.append(f"导语称「{raw}{unit}」，删后正文该字仅出现 "
                         f"{kept_text.count(unit)} 次，请核对分项是否被删残")
    return "；".join(dict.fromkeys(warns)) if warns else None


def report(path, only_sec=None, top=None, with_word=False):
    body = open(path, encoding="utf-8").read()
    items = find_items(body)
    over = [x for x in items if x[4] > 0]
    if only_sec:
        over = [x for x in over if only_sec in x[0]]
    over.sort(key=lambda x: -x[4])
    if top:
        over = over[:top]

    print(f"trim.py {VERSION}　{os.path.basename(path)}")
    n_over = len([x for x in items if x[4] > 0])
    # 逼近上限：余量 ≤5%（即 200 字上限下余 10 字以内）。这是"200—211 字
    # 反复拉锯"的高危区——现在没超，但下次改稿一动就超，所以要提示。
    # 用 95% 而非 90%：90% 太宽，有的稿一半条目都算"逼近"，提示等于没有。
    NEAR_RATIO = 0.05
    near_items = [x for x in items if -int(x[3] * NEAR_RATIO) <= x[4] <= 0]
    print(f"正文条目 {len(items)} 条 ｜ 超限 {n_over} 条"
          f" ｜ 逼近上限（余量≤5%）{len(near_items)} 条")

    def show_near(cap_n=12):
        if not near_items:
            return
        # 按 "值不值得看" 排序：余量越小越靠前（200 满格的排最前）
        rows = sorted(near_items, key=lambda x: -(x[2] / x[3]))
        print(f"\n--- 逼近上限 {len(near_items)} 条（余量 ≤10 字，再改一句就会超）---")
        for sec, it, n, cap, over_n in rows[:cap_n]:
            print(f"  「{sec}」{n}／{cap}　余 {cap - n} 字　{brief(it, 46)}")
        if len(rows) > cap_n:
            print(f"  ……另有 {len(rows) - cap_n} 条，用 --json 取全量")

    if not over:
        print("\n  ✅ 无超限条目，无需压缩。")
        show_near()
        return 0

    print(f"\n{'=' * 70}")
    for idx, (sec, it, n, cap, over_n) in enumerate(over, 1):
        print(f"\n【{idx}】「{sec}」{n} 字／上限 {cap}　→ 需删 {over_n} 字")
        text = clean(it)
        sents = split_sentences(text)

        if len(sents) <= 1:
            # 单句长稿：按分句列出来，让编辑自己选丢哪一组
            cl = split_clauses(text)
            if len(cl) <= 1:
                print("     （无法切分——本条为单句短稿，建议手工整句重写）")
                continue
            print(f"     本条为单句多数据并列，共 {len(cl)} 个分句：")
            for no, c in enumerate(cl, 1):
                _, ln, ncnt, _ = sent_stat(c)
                print(f"       分句{no} [{ln}字·数据{ncnt}项] {brief(c, 50)}")
            print("     → 保留 2—3 组核心数据，其余删除或转表格；"
                  "并列数据删整组不删单项")
            continue

        print(f"     本条 {len(sents)} 句：")
        for i, s in enumerate(sents):
            _, sn, _, _ = sent_stat(s)
            print(f"       句{i+1} [{sn}字·{sent_tags(s, i, len(sents))}] {brief(s, 50)}")

        sel, acc = best_combo(sents, over_n)
        if sel is None:
            print(f"     ⚠ 删任何单句都不够——只能改转述或拆条（拆条优于抠字）")
            continue

        # 超额过多就当没建议：只超 1 字却让删 16 字，编辑不会照做，
        # 反而多花一轮判断。这种情况直接说"改几个字即可"。
        if acc > max(over_n * 2.5, 12):
            print(f"     💡 只超 {over_n} 字——不值得整句删（最近可删句 {acc} 字）。")
            # 先看有没有修辞可抠
            sg = suggestions(it)
            shown = 0
            for lv, label, frag, ln in sg:
                if shown >= 3:
                    break
                print(f"        [L{lv}] {label}：{frag}（-{ln}）")
                shown += 1
            if shown and sum(x[3] for x in sg) >= over_n:
                continue
            # 没有修辞可抠：多半是数据密集型，给"数据瘦身"方案
            dense = []
            for i, s in enumerate(sents):
                _, sn, ncnt, _ = sent_stat(s)
                if ncnt >= 3:
                    dense.append((i + 1, sn, ncnt))
            if dense:
                print(f"        本条为数据密集型，无修辞可删。数据瘦身可选：")
                for no, sn, ncnt in sorted(dense, key=lambda x: -x[2])[:3]:
                    per = sn / ncnt
                    save = int(per * max(1, ncnt // 2))
                    print(f"         句{no}：{sn}字含 {ncnt} 项数据，"
                          f"砍掉半数数据约省 {save} 字（保留榜首／总额等首项）")
                if over_n >= 20:
                    print(f"        → 或整条拆两条：本条数据足以独立成篇")
            else:
                print(f"        本条无数据密集句，也不宜整句删——建议并进上一条合并叙述")
            continue

        nos = "、".join(f"句{i+1}" for i in sorted(sel))
        kept = "".join(s for i, s in enumerate(sents) if i not in sel)
        print(f"     ✅ 最少删法：删 {nos}（-{acc} 字）→ 余 {n - acc} 字")
        if acc - over_n >= 25:
            print(f"        注：删完超出目标 {acc - over_n} 字，可只改其中一句为转述以少删")

        warn = lead_conflict(sents[0], kept)
        if warn:
            print(f"     ⚠ 导语塌陷风险：{warn}")
            print(f"        → 此条建议改拆两条，或保留分项、改从别处压缩")

        if with_word:
            sg = suggestions(it)
            if sg:
                pick, a2 = [], 0
                for lv, label, frag, ln in sg:
                    if a2 >= over_n:
                        break
                    pick.append((lv, label, frag, ln))
                    a2 += ln
                print(f"     词级微调（累计 {a2} 字）：")
                for lv, label, frag, ln in pick:
                    print(f"       [L{lv}] {label}：{frag}（-{ln}）")

    print(f"\n{'=' * 70}")
    print("用法：先按建议删整句（倒金字塔末句优先、背景句优先），够数就停。")
    print("      整句删掉一组数据，比抠掉几个数字安全——抠数字会触发复述核对。")
    print("      首句（导语）不删：它是本条结论，删了条目就废了。")
    show_near()
    return len(over)


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    path = args[0]
    if not os.path.exists(path):
        print(f"找不到文件：{path}")
        return 2
    only_sec = None
    top = None
    for a in args[1:]:
        if a.startswith("--sec="):
            only_sec = a.split("=", 1)[1]
        elif a.startswith("--top="):
            top = int(a.split("=", 1)[1])
    if "--json" in args:
        body = open(path, encoding="utf-8").read()
        data = []
        for s, it, n, c, o in find_items(body):
            if o <= 0:
                continue
            text = clean(it)
            sents = split_sentences(text)
            sel, acc = best_combo(sents, o) if len(sents) > 1 else (None, 0)
            kept = "".join(x for i, x in enumerate(sents) if sel and i not in sel)
            data.append({"节": s, "字数": n, "上限": c, "超": o,
                         "摘要": brief(it, 40),
                         "删句": [i + 1 for i in sorted(sel)] if sel else [],
                         "可减字数": acc,
                         "导语风险": lead_conflict(sents[0], kept) if sel else None})
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    return 0 if report(path, only_sec, top, "--word" in args) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())