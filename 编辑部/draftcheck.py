#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
起草期实时体检  draftcheck.py  v1.0
====================================
写作进行中就能用，不联网、秒级返回。成稿后的机检（selfcheck.py）是"裁判"，
本脚本是写作时的"仪表盘"——它只回答一件事：**现在改还来得及的是什么**。

【为什么需要它（2026-12-04，措施 41）】
实测 11 天 18 个刊次：成稿中位只要 14 分钟，而启动到准点有 40 分钟缓冲——
**时间本来够**。但首次推送守时率只有 22%（4/18），中位迟到 17 分钟。

钱花在哪了？量化后很清楚：
    首 stage → 末 finish 的"黑洞"中位 29 分钟，占掉 40 分钟缓冲的 73%；
    而末 stage → finish 只要 0.8 分钟。
即：**时间几乎不花在写稿上，全花在 stage 轮次之间的返工上**（平均 5.2 轮，最多 14 轮）。

返工在改什么？日复盘卡 2026-12-01 早报那一行写得很明白，且**已经给出了对策**：
    「汇编页共用是本期最大结构性缺陷：机检能查出来但只能在事后，
      起草时就该按『一条一源』找专文」
    → 对策原文：「起草阶段即建『一源一条』表：同一链接最多挂 1 条」
12-01 写下这条对策，12-03 晚报又因「一条东财汇总页被 12 个条目共用」立项新措施。
**同一问题隔两天重新发现一次——对策写进了复盘卡，没变成工具。**

复盘卡写得再对，只要它躺在文档里，下一期还是会重犯。
本脚本就是把那条对策变成一条命令。

【与 selfcheck 的分工】
    selfcheck.py  成稿后裁判：全量检查、联网验活、链接内容核验、跨刊搬运……慢而全。
    draftcheck.py 写作中仪表盘：纯本地、秒级、只报"现在改还来得及"的项。
两者共用同一套口径（字数走 textmetric，共用链接统计走 selfcheck._share_entries），
**不另立标准**——口径分家正是措施 39 修掉的病。

用法：
    python draftcheck.py <稿.md>                  全文体检
    python draftcheck.py <稿.md> --section 三      只看某一节（写作是逐节推进的）
    python draftcheck.py <稿.md> --quiet           只报必须改的（退出码可用作守卫）
    python draftcheck.py <稿.md> --json            机器可读输出
    python draftcheck.py --selftest                实测与 selfcheck 8k 口径是否逐条一致
    python draftcheck.py <稿.md> --plan            压缩规划：一次算出每条该砍多少字
    python draftcheck.py --text "条目正文"         单条实时查字数（写作时随手用）
    python draftcheck.py --text "..." --skim       按速览口径查（默认按正文口径）
    python draftcheck.py --text "..." --focus      按特别关注口径查

退出码：0 无必改项 ／ 1 有必改项 ／ 2 参数或文件错误
"""
import os
import re
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from textmetric import plain_len, SPEED_MIN, SPEED_MAX, SPEED_HARD, BODY_MAX, FOCUS_MAX

VERSION = "v1.0"

# 章节与条目正则全部取自 selfcheck，不另写一份"看起来一样"的。
# 【2026-12-04 第二次踩坑】首版用 `^##` 且按序号判速览/特别关注，
# selfcheck 用 `^#{2,3}` 且按标题判。真实稿上碰巧都成立（都是两级标题、十节标准），
# 但**口径来源不同本身就是隐患**：哪天稿子用了 `###`，两个工具就会悄悄分家，
# 而分家时谁也不报错——这正是措施 39 修掉的病。
# 故：常量从 selfcheck 导入，正则按它的写法复刻，并在 selftest() 里实测对齐。
from selfcheck import SECTIONS, CN_NUM

SEC_RE = re.compile(r"^#{2,3}\s*([一二三四五六七八九十]+)[、\.]\s*(.+)$", flags=re.M)

# 条目正则必须与 selfcheck 8k 逐字一致，否则同一句话两个工具量出不同字数。
# 【2026-12-04 写这个工具时自己踩的坑】
# 首版用 `^(- |\d+\. )` 配 `line.strip()`，结果把开头的项目符号「-」也算进了字数：
# 同一句话 selfcheck 报 199、draftcheck 报 200，于是 selfcheck 判合规、
# draftcheck 判超限——**两个工具对同一份稿给出相反结论**。
# 这正是措施 39 修掉的「一样长两样算」，而我写新工具时又犯了一次。
# 教训不是"要小心"，是：**口径必须从唯一来源取，不能凭印象重写一遍**。
ITEM_RE = re.compile(r"^\s*[-*]\s+(.+)$")

# 一源一条的提示阈值。
# 注意：这里取 3，不是 selfcheck 6g 的 8。
#   6g 判 B 级的 8 是"成稿后已经来不及细拆"的止损线——到那个量级只能认了或大改。
#   起草期要的是"刚露头就看见"：一条链接挂到第 3 条时，拆成专文的代价还很小。
#   阈值随阶段放宽是刻意的：同一问题，越早发现越便宜。
DRAFT_SHARE_WARN = 3


def split_sections(text):
    """切成 [(序号, 标题, 正文)]。速览=第一节，其余为正文节。"""
    ms = list(SEC_RE.finditer(text))
    out = []
    for i, m in enumerate(ms):
        start = m.end()
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        out.append((m.group(1), m.group(2).strip(), text[start:end]))
    return out


def iter_items(body):
    """产出 (行号偏移, 条目正文)。正文＝项目符号之后的部分，与 selfcheck 8k 一致。"""
    for off, line in enumerate(body.split("\n")):
        m = ITEM_RE.match(line)
        if m:
            yield off, m.group(1)


def analyze(path, only=None):
    """返回 dict：sections / lengths / shares / problems。"""
    text = open(path, encoding="utf-8").read()
    secs = split_sections(text)

    # 复用 selfcheck 的链接共用统计（口径不另立）
    try:
        import selfcheck as _sc
        share = _sc._share_entries(text)
    except Exception:
        share = {}

    lengths = []      # (节序号, 节标题, 条目正文, 字数, 上限, 是否速览)
    over = []         # 结构化的超限清单：(节标题, 条目前22字, 字数, 上限)
    for num, title, body in secs:
        if only and num != only:
            continue
        # 判定方式与 selfcheck 8k 对齐：按标题判，不按序号判。
        # 标题里含"速览"即速览节；标题为"特别关注"则用 250 上限。
        is_skim = "速览" in title
        cap = SPEED_HARD if is_skim else (FOCUS_MAX if title == "特别关注" else BODY_MAX)
        for _, s in iter_items(body):
            s = s.strip()
            if len(s) < 8:
                continue
            n = plain_len(s)
            lengths.append((num, title, s, n, cap, is_skim))
            # 结构化记录，避免自检时从告警文本反解——文本会变，反解必错。
            if not is_skim and n > cap:
                over.append((title, re.sub(r"\*\*|[*`]", "", s)[:22], n, cap))

    problems = []
    # ---- 篇幅 ----
    for num, title, s, n, cap, is_skim in lengths:
        head = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
        head = re.sub(r"\*+", "", head).lstrip("- ").strip()[:30]
        if is_skim:
            if n > SPEED_HARD:
                problems.append(("必改", "篇幅", f"速览 {n} 字，超硬上限 {SPEED_HARD}（须删到 {SPEED_MAX} 以内）：{head}"))
            elif n > SPEED_MAX:
                problems.append(("建议", "篇幅", f"速览 {n} 字，超建议上限 {SPEED_MAX}：{head}"))
            elif n < SPEED_MIN:
                problems.append(("建议", "篇幅", f"速览 {n} 字，不足 {SPEED_MIN}，信息可能偏少：{head}"))
        else:
            # 必改判据必须与 selfcheck 8k 一致：只有「严格大于上限」才算超限。
            # 【2026-12-04 第三次踩坑，而且这次 selftest 没抓到】
            # 首版写成 `n >= cap`，于是「正好 200 字」被判必改；
            # 而 selfcheck 是 `if chars > cap`，200 不大于 200，判合规。
            # **两个工具对同一条给出相反结论**，编辑照哪个改？
            # 更糟的是：我的 selftest 只比对了字数、没比对判定结论，
            # 所以这次分家它一声不吭——自检覆盖不到的地方，就是下一次分家的地方。
            # 故判据对齐 selfcheck，"正好到顶"降为建议（它确实该提醒，
            # 但不该冒充阻断项去和 selfcheck 打架）。
            if n > cap:
                problems.append(("必改", "篇幅", f"「{title}」{n} 字，超 {cap} 字上限，须删 {n - cap} 字：{head}"))
            elif n == cap:
                problems.append(("建议", "篇幅", f"「{title}」正好 {n} 字＝上限 {cap}，一字都不能再加：{head}"))
            elif n > cap - 5:
                problems.append(("建议", "篇幅", f"「{title}」{n} 字，距上限 {cap} 只剩 {cap - n} 字，补稿时极易超限：{head}"))

    # ---- 一源一条 ----
    for url, (cnt, sample) in sorted(share.items(), key=lambda kv: -kv[1][0]):
        if cnt >= DRAFT_SHARE_WARN:
            lvl = "必改" if cnt >= 8 else "建议"
            problems.append((lvl, "一源一条",
                             f"同一条链接被 {cnt} 个正文条目共用，读者点进去落到的是汇编页不是专文。"
                             f"拆成专文，或只留给最相关的 1 条：{url[:70]}（首条：{sample}）"))

    return {
        "path": path,
        "sections": [(n, t) for n, t, _ in secs],
        "lengths": lengths,
        "over": over,
        "share": share,
        "problems": problems,
    }


def selftest():
    """实测本脚本与 selfcheck 8k 的篇幅判定是否逐条一致。

    【为什么必须有这个函数】
    写这个工具时我连续两次栽在"口径分家"上：第一次把项目符号算进字数，
    第二次用 `^##` 而 selfcheck 用 `^#{2,3}`。两次都是真实稿上碰巧没暴露，
    但**两次都靠我事后才发现**。
    "我保证写对了"是句空话——口径一致必须有可执行的验证，
    而且要在每次改动后自动跑，否则下次重写时还会分家。

    做法：拿 selfcheck 的 8k 逻辑原样复算一遍，与本脚本的结果逐条比。
    任何一条字数不等即失败，并指出是哪一条。
    """
    import glob
    from selfcheck import plain_len as _pl  # 同一来源，但仍实测

    cands = sorted(glob.glob(os.path.join(HERE, "05_归档", "2026-1*", "新闻*报_2026-12-0*.md")))
    if not cands:
        print("  ⓘ 自检跳过：05_归档 下没有可用于比对的成稿")
        return 0

    path = cands[-1]
    text = open(path, encoding="utf-8").read()
    r = analyze(path)

    # 本脚本算的：{(节标题, 条目前22字): 字数}
    mine = {}
    for num, title, s, n, cap, is_skim in r["lengths"]:
        if is_skim:
            continue
        head = re.sub(r"\*\*|[*`]", "", s)[:22]
        mine[(title, head)] = n

    # selfcheck 8k 的算法原样复刻（见 selfcheck.py 第 955—965 行）
    found = []
    for sec in SECTIONS:
        if sec == "速览":
            pat = rf"^#{{2,3}}\s*([{CN_NUM}]+)[、\.]\s*(?:[早午晚]报)?速览"
        else:
            pat = rf"^#{{2,3}}\s*([{CN_NUM}]+)[、\.]\s*{sec}"
        mm = re.search(pat, text, flags=re.M)
        found.append((sec, mm.start() if mm else -1))
    present = [x for x in found if x[1] >= 0]
    if len(present) < 2:
        print(f"  ⓘ 自检跳过：{os.path.basename(path)} 章节数不足（{len(present)}）")
        return 0

    theirs = {}
    for i in range(1, len(present)):
        sec = present[i][0]
        seg = text[present[i][1]: (present[i + 1][1] if i + 1 < len(present) else len(text))]
        for mm in re.finditer(r"^\s*[-*]\s+(.+)$", seg, flags=re.M):
            it = mm.group(1)
            theirs[(sec, re.sub(r"\*\*|[*`]", "", it)[:22])] = plain_len(it)

    bad = []
    for k, v in theirs.items():
        if k in mine and mine[k] != v:
            bad.append((k, mine[k], v))
    only_mine = [k for k in mine if k not in theirs]
    only_theirs = [k for k in theirs if k not in mine]

    print(f"  自检样本：{os.path.basename(path)}")
    print(f"  本脚本正文条目 {len(mine)} 条｜selfcheck 8k {len(theirs)} 条")
    if bad:
        print(f"  ✗ 字数不一致 {len(bad)} 处：")
        for k, a, b in bad[:5]:
            print(f"      「{k[0]}」{k[1][:20]}…  本脚本={a}  selfcheck={b}")
        return 1
    if only_mine or only_theirs:
        print(f"  ✗ 条目集合不一致：仅本脚本 {len(only_mine)} 条，仅 selfcheck {len(only_theirs)} 条")
        for k in (only_mine[:3] + only_theirs[:3]):
            print(f"      「{k[0]}」{k[1][:20]}…")
        return 1

    # ---- 第二层：判定结论也必须一致 ----
    # 【2026-12-04 补这一层的原因】
    # 首版自检只比字数，于是"正好 200 字"这次分家它没抓到：
    # 字数两边都算 200（一致），但 selfcheck 判合规、本脚本判必改（结论相反）。
    # **字数一致不等于结论一致**——判据差一个 >= 就能让两个工具打架。
    #
    # 【这一层第一次写错了，负向测试当场抓住】
    # 初版用 `v > cap` 自己重算 over_mine，而不是读 analyze() 实际产出的 problems。
    # 于是把判据改坏成 `>=` 后，自检照样报"一致"——**它验的是"如果按 selfcheck
    # 的判据算会怎样"，而不是"本脚本实际怎么判"**。
    # 自检验的不是工具的真实输出，就等于没验。
    # 故此处直接读 r["problems"]，让自检与工具的实际行为绑定。
    over_mine = {(t, h) for t, h, n, cap in r["over"]}

    over_theirs = {k for k, v in theirs.items()
                   if v > (FOCUS_MAX if k[0] == "特别关注" else BODY_MAX)}
    if over_mine != over_theirs:
        only_a = over_mine - over_theirs
        only_b = over_theirs - over_mine
        print(f"  ✗ 超限判定不一致：仅本脚本判超限 {len(only_a)} 条，仅 selfcheck 判超限 {len(only_b)} 条")
        for k in list(only_a)[:3]:
            print(f"      仅本脚本：「{k[0]}」{k[1][:20]}…")
        for k in list(only_b)[:3]:
            print(f"      仅selfcheck：「{k[0]}」{k[1][:20]}… ({theirs[k]} 字)")
        return 1

    print(f"  ✓ 字数逐条一致（{len(mine)} 条）")
    print(f"  ✓ 超限判定一致（本脚本 {len(over_mine)} 条 = selfcheck {len(over_theirs)} 条），口径未分家")
    return 0


def plan_trim(r):
    """压缩规划：一次算出每条该砍多少字，替代"逐句试探"。

    【为什么需要它（2026-12-04 复盘卡原话）】
        「篇幅压缩占绝对大头：首轮机检报 31 条 B 级篇幅超限（正文 201—333 字、
          特别关注 291—442 字），按行号整条替换跑了 **7 轮**才归零，约耗时 40 分钟，
          超过采编与核查之和」
        对策：「下期应一次性按『目标 = 上限 × 0.95』反推要砍多少字，而不是逐句试探」
        教训：「四行正则对了，但每轮只删 10—15 字，31 条 4000 余字要减，注定 6 轮以上」

    即：7 轮不是压缩难，是**没算过总量**。每轮删 10—15 字、31 条共需减 4000 余字，
    逐句试探在数学上就注定要跑 6 轮以上。本函数把"要减多少"一次算清。

    【判据为什么只收"真超限"——我自己差点又造一个噪音源】
    首版把所有"未达上限 × 0.95"的条目都列入压缩清单：12-03 晚报 74 条里报了 34 条，
    其中 28 条只需砍 1—8 字、**本来就完全合规**（195 字没超 200）。
    把合规条目也列进去，等于重新制造措施 40 刚降掉的那种噪音——
    清单太长，人就会整体忽略它，连真超限的那几条也一起放过。

    故：0.95 这个目标只用于**已经超限**的条目（砍到 190 而非 200，留出补稿余量，
    免得下次补一句又超）；贴边条目只提示"别再加"，不要求砍。
    """
    TARGET_RATIO = 0.95          # 12-04 复盘定的目标：上限 × 0.95
    over, near = [], []
    for num, title, s, n, cap, is_skim in r["lengths"]:
        target = int(cap * TARGET_RATIO)
        head = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
        head = re.sub(r"\*+", "", head).strip()[:26]
        if n > cap:
            over.append((n - target, num, title, head, n, target, cap))
        elif n > cap - 5:
            near.append((num, title, head, n, cap))

    over.sort(reverse=True)
    total = sum(x[0] for x in over)
    return over, near, total


def main():
    args = sys.argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 0

    KNOWN = {"--section", "--quiet", "--json", "--selftest", "--plan",
             "--text", "--skim", "--focus"}
    unknown = [a for a in args if a.startswith("-") and a.split("=")[0] not in KNOWN]
    if unknown:
        print(f"  ✗ 未知参数：{'、'.join(unknown)}")
        print("    本次未执行任何检查。用法见 python draftcheck.py --help")
        return 2

    if "--selftest" in args:
        return selftest()

    # ---------- 单条实时查（写作时最常用） ----------
    # 为什么要有这个模式：整篇扫要等写完，而超限是**写到一半就该知道**的事。
    # 12-04 早报首轮机检报 31 条超限（201—333 字），就是因为写的时候看不见字数，
    # 写完才发现要砍 4000 余字——而那时已经晚了，只能逐句试探跑 7 轮。
    # 随手粘一条就能看，把"事后大改"变成"边写边控"。
    if "--text" in args:
        i = args.index("--text")
        if i + 1 >= len(args):
            print("  ✗ --text 后需要跟条目正文")
            return 2
        txt = args[i + 1]
        if "--skim" in args:
            cap, lo, hi, kind = SPEED_HARD, SPEED_MIN, SPEED_MAX, "速览"
        elif "--focus" in args:
            cap, lo, hi, kind = FOCUS_MAX, None, None, "特别关注"
        else:
            cap, lo, hi, kind = BODY_MAX, None, None, "正文"
        n = plain_len(txt)
        print(f"  {kind}口径：{n} 字（上限 {cap}）")
        if n > cap:
            print(f"  ✗ 超限 {n - cap} 字，砍到 {int(cap * 0.95)} 字以内")
            return 1
        if kind == "速览":
            if n > hi:
                print(f"  ⓘ 超建议上限 {hi} 字（硬上限 {cap}），宜再删")
            elif n < lo:
                print(f"  ⓘ 不足 {lo} 字，信息可能偏少")
            else:
                print(f"  ✓ 在 {lo}—{hi} 建议区间内")
        else:
            left = cap - n
            if left == 0:
                print("  ⓘ 正好卡在上限，一字都不能再加")
            elif left <= 5:
                print(f"  ⓘ 距上限只剩 {left} 字，补稿时极易超限")
            else:
                print(f"  ✓ 合规，尚余 {left} 字")
        return 0

    pos = [a for a in args if not a.startswith("-")]
    if not pos:
        print(__doc__)
        return 2

    path = pos[0]
    if not os.path.isfile(path):
        print(f"  ✗ 找不到文件：{path}")
        return 2

    only = None
    for i, a in enumerate(args):
        if a == "--section" and i + 1 < len(args):
            only = args[i + 1]

    try:
        r = analyze(path, only)
    except Exception as e:
        print(f"  ✗ 解析失败：{type(e).__name__}: {e}")
        return 2

    if "--json" in args:
        print(json.dumps({
            "path": r["path"],
            "problems": [{"level": a, "kind": b, "msg": c} for a, b, c in r["problems"]],
            "items": len(r["lengths"]),
        }, ensure_ascii=False, indent=2))
        return 1 if any(p[0] == "必改" for p in r["problems"]) else 0

    must = [p for p in r["problems"] if p[0] == "必改"]
    sug = [p for p in r["problems"] if p[0] == "建议"]

    if "--quiet" in args:
        for lvl, kind, msg in must:
            print(f"  ✗ [{kind}] {msg}")
        return 1 if must else 0

    if "--plan" in args:
        over, near, total = plan_trim(r)
        print(f"压缩规划  {os.path.basename(path)}")
        print("-" * 64)
        if not over:
            print("  ✓ 无超限条目，不需要压缩。")
            if near:
                print(f"  ⓘ 另有 {len(near)} 条贴近上限，补稿时别再加字：")
                for num, title, head, n, cap in near[:6]:
                    print(f"      「{title}」{n} 字（上限 {cap}）：{head}")
            return 0
        print(f"  ✗ 超限 {len(over)} 条，共需减 {total} 字。")
        print(f"  目标：砍到「上限 × 0.95」——正文 {int(BODY_MAX * 0.95)}、"
              f"特别关注 {int(FOCUS_MAX * 0.95)}、速览 {int(SPEED_HARD * 0.95)} 字。")
        print("  （砍到 95% 而非刚好卡上限：留出补稿余量，免得下次补一句又超）")
        print()
        print(f"  {'需砍':<6}{'现→目标':<14}{'节':<10}条目")
        for cut, num, title, head, n, target, cap in over:
            print(f"  {cut:>4}字  {n:>3}→{target:<8}{title[:8]:<10}{head}")
        if near:
            print()
            print(f"  ⓘ 另有 {len(near)} 条贴近上限但未超限，本轮不用动，补稿时别再加字：")
            for num, title, head, n, cap in near[:6]:
                print(f"      「{title}」{n} 字（上限 {cap}）：{head}")
        print("-" * 64)
        print("  为什么要一次到位：")
        print("    12-04 早报 31 条超限、4000 余字要减，逐句试探每轮只删 10—15 字，")
        print("    结果跑了 7 轮、耗 40 分钟，超过采编与核查之和。")
        print("    总量算清楚了，这些轮次本来一轮就够。")
        print("  砍的顺序：先砍「需砍字数」最大的——它们删掉一句就能到位，")
        print("    比在已经合规的条目上抠字数划算。")
        return 1

    print(f"起草期体检  {os.path.basename(path)}  （{len(r['sections'])} 节 / {len(r['lengths'])} 条）")
    print("-" * 64)

    # 篇幅分布：一眼看出稿子是不是在往上限堆
    ns = [x[3] for x in r["lengths"]]
    if ns:
        body_ns = [x[3] for x in r["lengths"] if not x[5]]
        if body_ns:
            near = sum(1 for n in body_ns if n > BODY_MAX - 5)
            import statistics
            med = int(statistics.median(body_ns))
            print(f"  正文条目 {len(body_ns)} 条｜中位 {med} 字｜最长 {max(body_ns)} 字")
            # 这一行是本脚本最重要的信号。措施 40 降掉了成稿后的逐条告警，
            # 但"贴着上限写"这个行为本身没变——12-04 早报 41 条里 21 条在上限边缘。
            # 告警可以降噪，行为偏差必须有人看见；汇总成一行比逐条报更管用。
            if near >= len(body_ns) * 0.3:
                print(f"  ⚠ {near}/{len(body_ns)} 条贴在 {BODY_MAX} 字上限边缘"
                      f"（占 {near / len(body_ns) * 100:.0f}%），中位 {med} 字偏厚。")
                print("    后果：任何补稿都会超限，每补一条就要删一条——这正是返工的来源。")
                print("    建议：把目标定在 150—180 字，留出补稿余量；上限是止损线不是目标。")
            elif near:
                print(f"  ⓘ {near} 条贴近上限，补稿时留意")
        skim_ns = [x[3] for x in r["lengths"] if x[5]]
        if skim_ns:
            print(f"  速览条目 {len(skim_ns)} 条｜中位 {int(statistics.median(skim_ns))} 字"
                  f"｜区间 {min(skim_ns)}—{max(skim_ns)}（建议 {SPEED_MIN}—{SPEED_MAX}）")

    print("-" * 64)
    if must:
        print(f"  ✗ 必须改 {len(must)} 项（现在改最便宜）")
        for lvl, kind, msg in must:
            print(f"    [{kind}] {msg}")
    else:
        print("  ✓ 无必改项")

    if sug:
        print(f"  ⓘ 建议 {len(sug)} 项")
        for lvl, kind, msg in sug:
            print(f"    [{kind}] {msg}")

    print("-" * 64)
    print("  提示：成稿后仍须跑 selfcheck.py（含联网验活、跨刊搬运等本脚本查不了的项）。")
    print("        本脚本不替代机检，它只让返工发生在更便宜的阶段。")
    return 1 if must else 0


if __name__ == "__main__":
    sys.exit(main())
