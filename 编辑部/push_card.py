#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编辑部微信推送  push_card.py  v3.0
====================================
把一份成稿推送到个人微信（**纯文本 + 裸网址**，这是本通道唯一可靠形态）。

━━ 协议结论（2026-11-24 实测，勿再改动）━━━━━━━━━━━━━━━━━━━━━━━━━━━
1) 本通道 item_list[].type 只有五种：1=文本 2=图片 3=语音 4=文件 5=视频。
   **没有 link_item / 卡片类型**，别试。发 type=2 会被当图片渲染成空白气泡。
2) 主动推送**必须带 context_token**（回复型协议）；它只能由「用户给 bot 发一条
   消息」后长轮询取得，取得后持久化复用。
3) 不要靠"预热 getupdates 抢窗口"——预热本身耗时 18s，窗口只有几秒，
   实测稳定失败（ret:-2 prepare failed）。这是 v2 走不通的根本原因。
4) 复用官方技能 wechat-clawbot-push 的 do_send()：它用持久化 token 发送，
   HTTP 200 且无 errcode 即成功，稳定可靠。

━━ ret:-2 "prepare failed"（2026-11-24 12:50 实测定位，最易误判）━━━━━━━━━━━━━
它**不是** token 过期（过期是 errcode -14），也**不是**鉴权失败、更不是报文写错。
判据（三组对照已跑）：
  · botToken 有效：POST getupdates 返回 HTTP 200 且带新 get_updates_buf，无 errcode；
  · 报文合法：删掉 msg 任一必填字段立刻变成 "invalid arguments"（校验层），
    只有字段齐全才报 "prepare failed"（准备层），说明已过参数校验；
  · 会话可写：getconfig 返回 typing_ticket、sendtyping 返回 ret:0。
真实含义：**该用户侧的下行会话已不活跃**（约 1 天无用户消息即失效），
或**单 context_token 的下行配额用尽**（约 10 条/会话）。协议内无自激活手段。
文献交叉印证：OpenClaw/飞书↔微信桥接排障报告（CSDN 两篇）与 clawhub
weixinclaw-proactive-push 均把 ret:-2 prepare failed 归为「用户侧下行会话过期」，
明确写"未激活时反复直接重跑必定再次 ret:-2"。

处理优先级：
  1) **唯一可靠解法：让用户在手机微信给 bot 发一条任意消息**（刷新下行会话），
     随后立刻重推。注意：WorkBuddy 主端也在轮询该 bot，用户消息可能被主端消费，
     因此 acquire 拿不到新 token 属正常，**这不影响 sendmessage**——
     会话被激活后，用**已有** context_token 即可发出去。
  2) 不要靠改报文（type/字段/context_token 位置/sync_buf 全试过，全部无效）。
  3) 不要靠预热 getupdates 抢窗口（耗时 18s，窗口只有几秒）。
  4) 不要用 --acquire 反复空跑：getupdates 返回 msgs:[] 即证明无新入站消息，
     重跑只会耗掉 35 秒。

context_token 失效时（errcode -14 / TOKEN_EXPIRED，与上面的 -2 不同）：
   在手机给 bot 发一条消息，然后执行
   python ~/.workbuddy/skills/wechat-clawbot-push/scripts/wechat_clawbot_push_mcp.py --acquire

用法：
    python push_card.py <成稿.md> --url <全文链接> [--dry-run] [--plain]

v3.2（2026-12-04 阅读体验专项）
------------------------------------------------------------------
推送文案由「三行字 + 裸网址」改为分层版式：刊名/日期/星期首行 →【头条】→
编号速览 → 条数/节数/阅读时长 → 独立成行的全文链接（微信只对独立成行的
网址做自动识别，前面垫一句引导语能提高点开率）。
条数与阅读时长取自 render_article 的同一口径，与文章页刊头一致。
`--plain` 退回 v3.1 极简版式。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_article import parse_sections, count_items, plain_chars   # noqa: E402

VERSION = "v3.2"

# 官方推送桥（持久化 context_token），路径固定于本机技能目录
BRIDGE = os.path.expanduser(
    "~/.workbuddy/skills/wechat-clawbot-push/scripts/wechat_clawbot_push_mcp.py")

DEFAULT_BASE = "https://daily-brief-82994.app.workbuddy.host"
DEFAULT_SHARE = "73E3HRO2QN"

TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "07_临时")
TIMING_LOG = os.path.join(TMP, "publish_timing.log")


def log_direct(kind, ok, detail=""):
    """直接调用本脚本时也留痕（v3.1，2026-12-02 措施 33）。

    背景：publish.py 只在推送成功后写台账，本脚本一行不写。
    于是「读者没收到」这件事在台账上只有两种形态：一行 stage，
    或者干脆空白——**看不出到底是推失败，还是根本没推**。
    12-02 午报就是后者：12:03 stage 成功，finish 从未执行，
    台账干净得像一切正常，直到 19:39 才被发现。

    现在：凡本脚本真的尝试发送（非 dry），无论成败都追加一行 finish-DIRECT，
    让"失败"在台账上成为一个可见事实，而不是一处空白。
    带 --no-log 可关闭（供 publish.py 调用时使用，避免重复记账）。
    """
    import datetime as _dt
    try:
        os.makedirs(TMP, exist_ok=True)
        stamp = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        flag = "finish-DIRECT" if ok else "finish-FAILED"
        note = "直调 push_card，读者" + ("已收到" if ok else "未收到")
        if detail:
            note += "｜" + str(detail)[:120].replace("\t", " ").replace("\n", " ")
        with open(TIMING_LOG, "a", encoding="utf-8", newline="\n") as f:
            f.write(f"{stamp}\t{kind}\t{flag}\t0s\t{note}\n")
    except Exception:
        pass

# 摘要最多带几条，太多会把链接顶出屏幕
DESC_MAX = 4
# 单条速览在推送里的截断字数：微信一屏约 15 行，超了会把链接挤出首屏
HEAD_MAX = 34
RULE = "─" * 18
SLOT = {"新闻早报": "08:00", "新闻午报": "12:30", "新闻晚报": "21:00"}

_CN_NUM = "一二三四五六七八九十"


def with_share(url, share=None):
    """确保链接带上 sharecode；已带则原样返回。"""
    if not url or "sharecode=" in url:
        return url
    share = share or DEFAULT_SHARE
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}sharecode={share}"


def _short_date(d):
    """2026年12月4日 → 12月4日（推送首行省掉年份，标题里已有刊名）。"""
    m = re.match(r"^\d{4}年(.+)$", (d or "").strip())
    return m.group(1) if m else (d or "").strip()


def _cut(s, n=HEAD_MAX):
    s = re.sub(r"\s+", "", (s or "").strip())
    return s if len(s) <= n else s[:n - 1] + "…"


def _sec_count(n):
    """10 节写「十节」，其余写数字——读者一眼能认出"还是那个十节框架"。"""
    if n == 10:
        return "十节"
    if 0 < n <= 10:
        return f"{_CN_NUM[n - 1]}节"
    return f"{n} 节"


def build_message(md, url="", plain=False):
    """从成稿提炼推送文案。纯文本，微信不支持富文本。

    v3.2（2026-12-04 阅读体验专项）把文案从"三行字 + 一个裸网址"改成分层结构：
      · 首行刊名 + 日期 + 星期，一眼知道是哪天的哪一报；
      · 头条单独一行加【头条】标签，不再和速览混排；
      · 速览编号列出，条条对齐，手机上不串行；
      · 一行统计（条数 / 节数 / 预计阅读时长），与文章页刊头同源同数；
      · 链接单独成行并加引导语——微信只对独立成行的网址做自动识别，
        前面垫一句"点击下方链接"能显著提高点开率。
    `plain=True` 保留 v3.1 的极简版式，供需要最短文案的场合使用。
    """
    # 2026-11-28 修复：render_article.parse_sections 已改为返回三元组
    # (h1, sections, notice)，此处仍按二元组解包导致 ValueError。
    # 推送文案不需要刊头提示块，第三项丢弃。
    parsed = parse_sections(md)
    h1, sections = parsed[0], parsed[1]
    parts = [p for p in re.split(r"[\s　]+", h1.strip()) if p]
    pub = parts[0] if parts else "新闻简报"
    date = parts[1] if len(parts) > 1 else ""
    week = parts[2] if len(parts) > 2 else ""

    heads = []
    if sections:
        for ln in sections[0][1]:
            m = re.match(r"^\s*(?:\d+\.|[-*])\s+\*\*(.+?)\*\*", ln.strip())
            if m:
                heads.append(m.group(1).strip().rstrip("。"))
    title = heads[0] if heads else date or pub
    rest = heads[1:1 + DESC_MAX]

    # 条数、节数、阅读时长全部取自 render_article，与文章页刊头**同源**。
    # 旧版在这里自己数一遍，口径和页面不一致时，读者会怀疑"到底多少条"。
    total = count_items(sections)
    nsec = len(sections)
    mins = max(1, round(plain_chars(md) / 600))
    slot = SLOT.get(pub, "")

    if plain:
        lines = [f"【{pub}】{date} {week}".rstrip(), "", title]
        if rest:
            lines += [""] + [f"· {t}" for t in rest]
        lines += ["", url or "（全文链接缺失）"]
    else:
        head_line = f"{pub}｜{_short_date(date)} {week}".rstrip()
        if slot:
            head_line += f"｜{slot} 档"
        lines = [head_line, RULE, f"【头条】{title}"]
        if rest:
            lines += ["", "▍本期速览"]
            lines += [f"{i}. {_cut(t)}" for i, t in enumerate(rest, 1)]
        stats = f"本期 {total} 条 · {_sec_count(nsec)} · 约 {mins} 分钟读完"
        lines += ["", stats, RULE, "全文（点击下方链接阅读）↓", url or "（全文链接缺失）"]

    return {
        "text": "\n".join(lines),
        "title": title,
        "url": url,
        "badge": f"{pub}｜{total} 条",
        "pub": pub,
        "date": date,
        "week": week,
        "count": total,
        "sections": nsec,
        "minutes": mins,
    }


def token_status():
    """返回 (has_token, age_days, near_expiry)，用于推送前自检。"""
    cache_path = os.path.expanduser("~/.workbuddy/wechat-clawbot-push/push_cache.json")
    if not os.path.isfile(cache_path):
        return False, None, False
    try:
        import json, time
        with open(cache_path, encoding="utf-8") as f:
            d = json.load(f)
        if not d.get("context_token"):
            return False, None, False
        at = d.get("acquired_at")
        if not at:
            return True, None, True          # 无时间戳，保守视为临近失效
        age = (time.time() - at) / 86400
        return True, age, age >= 7
    except Exception:
        return False, None, False


def push(text):
    """调用官方桥发送。返回 (ok, detail)。"""
    if not os.path.isfile(BRIDGE):
        return False, f"找不到推送桥脚本：{BRIDGE}"
    sys.path.insert(0, os.path.dirname(BRIDGE))
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_wxpush_bridge", BRIDGE)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)          # 只加载，不启动 MCP
        ok, code, detail = mod.do_send(text)
        return ok, f"{code} | {detail}"
    except Exception as e:
        return False, f"调用推送桥异常：{e}"


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    dry = "--dry-run" in args
    # 【--no-log v3.1】2026-12-02 措施 33。
    # publish.py 的 do_push() 是 subprocess 调本脚本，它自己已经会记一行。
    # 若本脚本也记，一次推送就在台账上留两行，久了对账必乱。
    # 故：被 publish.py 调用时传 --no-log，本脚本不记；人手动直调时照记。
    nolog = "--no-log" in args
    # 【--plain v3.2】2026-12-04。默认用分层版式；需要最短文案时退回 v3.1 极简版式。
    plain = "--plain" in args
    url = ""
    share = None
    src = None
    for i, a in enumerate(args):
        if a == "--url" and i + 1 < len(args):
            url = args[i + 1]
        elif a == "--sharecode" and i + 1 < len(args):
            share = args[i + 1]
        elif not a.startswith("-") and os.path.isfile(a):
            src = a
    if not src:
        print("需要成稿路径")
        return 2

    url = with_share(url, share)

    with open(src, encoding="utf-8") as f:
        md = f.read()

    msg = build_message(md, url, plain=plain)
    print(f"push_card.py {VERSION}（纯文本 + 裸网址｜{'极简版式' if plain else '分层版式'}）")
    print(f"  刊别　：{msg['pub']}｜{msg['date']}｜{msg['week']}")
    print(f"  标题　：{msg['title']}")
    print(f"  条数　：{msg['count']} 条／{msg['sections']} 节／约 {msg['minutes']} 分钟")
    print(f"  链接　：{msg['url'] or '(未提供)'}")
    print(f"  字数　：{len(msg['text'])} 字符（微信单条上限 2048）")
    print("  —— 消息全文 ——")
    for line in msg["text"].split("\n"):
        print(f"    {line}")

    if dry:
        print("  —— DRY RUN，未发送 ——")
        return 0

    if not msg["url"]:
        print("  ！缺少全文链接，先发布文章页再推送（--url <链接>）")
        return 2

    has_tok, age, near = token_status()
    if not has_tok:
        print("  ！context_token 未就绪，需先授权：")
        print("     1) 手机微信给 bot 发任意一条消息")
        print(f"     2) python {BRIDGE} --acquire")
    elif near:
        print(f"  ！token 已缓存约 {age:.1f} 天，临近失效，建议尽快续期")
    else:
        print(f"  token 状态：正常（缓存 {age:.1f} 天）" if age is not None else "  token 状态：正常")

    ok, detail = push(msg["text"])
    print(f"  发送结果：{'成功 | ' + detail if ok else '失败 | ' + detail[:200]}")

    # 【直调也要留痕 v3.1】2026-12-02 措施 33。
    # 刊名取成稿文件名（与 publish.py 的 os.path.basename(src) 一致），
    # 不拼 msg["date"]——那是给人看的「2026年12月2日」，拼成台账键容易错位。
    if not nolog:
        log_direct(os.path.basename(src), ok, detail)
        print(f"  台账：已记一行 {'finish-DIRECT' if ok else 'finish-FAILED'}")
    if not ok and "TOKEN_EXPIRED" in detail:
        print("\n  ！context_token 已失效（errcode -14）。恢复步骤：")
        print("     1) 手机微信给 bot 发任意一条消息")
        print(f"     2) python {BRIDGE} --acquire")
    elif not ok and "prepare failed" in detail:
        # 实测结论：与 token 新旧、报文形态、鉴权均无关，是「用户侧下行会话不活跃／配额用尽」
        print("\n  ！ret -2 prepare failed —— 不是 token 过期、不是鉴权、不是报文问题。")
        print("    实测判据：botToken 有效（getupdates 200）、报文合法（缺字段报 invalid arguments）、")
        print("    会话可写（sendtyping ret:0）；只有下行会话不活跃时才报 prepare failed。")
        print("    唯一可靠解法：**用手机微信给这个 bot 发一条任意消息**，然后立刻重推。")
        print("    注意：WorkBuddy 主端也在轮询同一 bot，用户消息可能被主端消费，")
        print("    因此 --acquire 拿不到新 token 属正常，本就不影响发送；会话激活后旧 token 即可用。")
        print("    不要改报文、不要预热 getupdates、不要反复 --acquire 空跑（每次白耗 35 秒）。")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())