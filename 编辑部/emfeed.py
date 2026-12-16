#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
东方财富专栏信源  emfeed.py  v1.1  （2026-12-04 措施 43 修复回溯缺口）
================================================
把东方财富八个固定栏目接成一条命令，按刊别时间窗列出可采编条目。

为什么需要这个工具
----------------------------------------------------------------
此前东财只在《信源库》里占一行「东方财富 eastmoney.com　行情、财富号」。
实际用起来是**零散的、临时的**：想查晚间公告就手搜一次，想找政策就翻首页。
结果是——12-01 用户发来一条东财 21:00 晚报链接，逐条比对后确认
**9 条窗口内漏采**，其中头条级 1 条。漏的不是东财没发，是我们没有固定
入口去查它。

八个栏目里有五个是**每日定时的汇编型栏目**（早餐、午盘、晚间要闻、
公告快递、联播集锦、利好一览），发布时间极其稳定：06:00 / 11:30 /
19:32 / 20:37 / 21:00 / 21:53。这种准点特性对午报（12:30 截稿）特别
重要——19:32 的公告快递和 20:37 的利好一览正好落在晚报窗口里，
而 06:00 的早餐是早报窗口的补漏源。

栏目清单与实测口径（2026-12-04 逐个验证）
----------------------------------------------------------------
| 栏目 | column | 更新时点 | 形态 | 定性 |
|---|---|---|---|---|
| 财经早餐 | 1207 | 每交易日 06:00 | 汇编 | 线索源 |
| 午盘播报 | 7×24 快讯窗内 | 11:30 前后 | 快讯 | 可作来源 |
| 晚间要闻（财经晚报） | 1205 | 每交易日 21:00 | 汇编 | 线索源 |
| 公告速递 | 398 | 每交易日 19:32 | 汇编 | 线索源 |
| 7×24 小时快讯 | fastColumn | 实时 | 单条 | 可作来源 |
| 新闻联播集锦 | 1818 | 每晚 21:53 | 汇编 | 线索源 |
| 利好消息 | 1819 | 每晚 20:37 | 汇编 | 线索源 |
| 政策速递 | 见 --policy | 不定时 | 单条 | 可作来源 |

**关键区分**：不是所有东财栏目都是"汇总源"。7×24 快讯每条就是一条
独立新闻，标题即事实，可以直接作来源；财经早餐一条含几十条消息，
只能当线索。这一条区别写在输出里，避免把两者混用。

「政策速递」说明：东财**没有**名为「政策速递」的固定栏目（实测
stock/finance 两个频道的候选编码全部 404）。政策类内容散落在
7×24 快讯与焦点频道，故 `--policy` 走 7×24 快讯 + 关键词过滤，
不虚构一个不存在的栏目页。

「午盘播报」同理：无固定栏目页，取 7×24 快讯中 11:00—11:45 的条目
（即东财【午报】【盘中播报】系列）。

用法
----------------------------------------------------------------
  python emfeed.py                     # 默认早报窗（前日18:00—今08:00）
  python emfeed.py --kind 午报          # 午报窗（08:00—12:30）
  python emfeed.py --kind 晚报          # 晚报窗（12:30—21:00）
  python emfeed.py --all               # 八源全列，不筛时间
  python emfeed.py --source 早餐        # 只看一个源
  python emfeed.py --kind 午报 --json   # 机器可读
  python emfeed.py --probe             # 逐源连通性自检

返回码：0 正常；1 有源不可达；2 参数错误
"""

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

VERSION = "v1.1"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

LIST_API = ("https://np-listapi.eastmoney.com/comm/web/getNewsByColumns"
            "?client=web&biz=web_news_col&column={cid}&order=1"
            "&needInteractData=0&page_index=1&page_size={size}&req_trace=1")

FAST_API = ("https://np-weblist.eastmoney.com/comm/web/getFastNewsList"
            "?client=web&biz=web_724&fastColumn=&sortEnd={sort_end}"
            "&pageSize={size}&req_trace=1")

# 快讯接口一次 pageSize=200 只覆盖约 45 分钟（实测 10:12—10:56）。
# 【2026-12-04 复测，纠正初版判断】初版据此断言"不可能靠翻页覆盖早报 14 小时窗口"，
# 并把回溯起点改成「上一刊截稿时刻」。**这个判断是错的**，实测：
#   28 页 / 5.7 秒 / 覆盖 12.7 小时（平均 0.2 秒/页，夜间密度低时一页可跨 2 小时）。
# 翻页成本极低，真正的问题从来不是页数，是**回溯起点设错**。
#
# 由此引出一个更严重的缺陷（本次修复的核心）：
#   早报窗口 = 前日 18:00 — 当日 08:00，但 FAST_SINCE 早报被设为「当日 00:00」。
#   于是**前日 18:00—24:00 这 6 小时的快讯永远抓不到**。
#   而晚报截稿是 21:00，前日 21:00—24:00 既不在晚报窗口、也不在早报回溯范围内——
#   **彻底无主，没有任何一刊会采到它**。
#   这不是"重复采编可省"的取舍，是**采集盲区**。
#
# 现做法：回溯起点 = 本刊窗口起点（不省那 6 小时），页数按需给足，
# 并在**未触达起点时显式告警**——静默截断比不抓更危险，
# 因为它让人以为"这个窗口没有快讯"。
FAST_MAX_PAGES = 60

ARTICLE_TPL = "https://finance.eastmoney.com/a/{code}.html"

# ---------------------------------------------------------------- 源定义
# kind: 采集方式。column=列表接口；fast=7×24 快讯；fastwin=快讯+时间窗
# level: L=线索源（汇编，不可作出处）；S=可作来源（单条即事实）
# 顺序即去重优先级：**专题视图排在通用快讯之前**。
# 【2026-12-04 实测】初版把「政策速递」放在「7×24 快讯」之后，
# 去重时政策源被通用快讯吃掉，早报窗口内 57 条政策条目全部消失——
# 用户点 --source 政策 看得到，跑 --kind 早报 却一条没有。
# 政策速递与午盘播报都是 7×24 快讯的**过滤视图**，属同源，
# 故标注「亦见于」，不得当作两个独立来源交叉印证。
SOURCES = [
    {
        "key": "早餐", "name": "东方财富财经早餐", "kind": "column", "cid": 1207,
        "level": "L", "when": "每交易日 06:00",
        "note": "一条含十条以上要闻，只能当线索，须回溯原发媒体",
    },
    {
        "key": "午盘", "name": "午盘播报（7×24 快讯 11:00—11:45）",
        "kind": "fastwin", "win": ("11:00", "11:45"),
        "level": "S", "when": "交易日 11:30 前后",
        "note": "东财无独立「午盘播报」栏目页，取 7×24 快讯同时段条目",
    },
    {
        "key": "政策", "name": "政策速递（7×24 快讯关键词过滤）",
        "kind": "policy", "level": "S", "when": "不定时",
        "note": "东财无「政策速递」栏目页，从 7×24 快讯按政策主体词过滤",
    },
    {
        "key": "晚间", "name": "晚间要闻（东方财富财经晚报）",
        "kind": "column", "cid": 1205,
        "level": "L", "when": "每交易日 21:00",
        "note": "晚报为全天汇编，含新闻联播，只能当线索",
    },
    {
        "key": "公告", "name": "公告速递（重大事项公告最新快递）",
        "kind": "column", "cid": 398,
        "level": "L", "when": "每交易日 19:32",
        "note": "几十条公告的汇总页，须回溯巨潮/交易所公告",
    },
    {
        "key": "快讯", "name": "7×24 小时重要财经资讯",
        "kind": "fast", "level": "S", "when": "实时",
        "note": "每条独立成篇，标题即事实，可直接作来源",
    },
    {
        "key": "联播", "name": "新闻联播集锦", "kind": "column", "cid": 1818,
        "level": "L", "when": "每晚 21:53",
        "note": "联播要闻汇总，须回溯央视网原片",
    },
    {
        "key": "利好", "name": "上市公司利好消息一览", "kind": "column", "cid": 1819,
        "level": "L", "when": "每晚 20:37",
        "note": "利好名单汇总，且含推荐倾向，不可单独采用",
    },
]

SRC_BY_KEY = {s["key"]: s for s in SOURCES}

# 政策关键词：只取部委、监管、货币财政类主体词，避免把"政策面"泛化成一切。
# 【2026-12-04 实测校准】初版把"政策""印发""专项""发布通知"这类泛词也放进
# 关键词，回溯 12 小时命中 3935 条——等于没筛。泛词在快讯里几乎每条都有。
# 现只保留**明确的政策主体与政策工具**，泛词全部剔除。
POLICY_KW = [
    "国务院", "国常会", "发改委", "财政部", "央行", "人民银行", "证监会",
    "工信部", "商务部", "统计局", "海关总署", "能源局", "住建部", "国资委",
    "金融监管总局", "外汇局", "中办", "国办", "全国人大",
    "降准", "降息", "LPR", "逆回购", "MLF", "特别国债", "减税",
    "出口管制", "反垄断", "立案", "退市",
]

# 三刊时间窗（与采编 SOP 一致）
WINDOWS = {
    "早报": ("18:00", "08:00"),   # 前一日 18:00 — 当日 08:00
    "午报": ("08:00", "12:30"),
    "晚报": ("12:30", "21:00"),
}

# 【2026-12-04】原 FAST_SINCE 映射已删除。
# 初版用它单独维护一份"各刊回溯起点"，与 in_window() 里的窗口起点各算一遍；
# 把早报改成当日 00:00 时只改了 FAST_SINCE，没动 in_window——
# 于是"抓的起点"与"筛的起点"不一致，6 小时盲区由此产生。
# 现统一由 window_range() 一处给出，起点与筛选必然同源。
# 保留这行注释是为了拦住下一次"再加一份映射"。

WINDOWS_NOTE = "早报平日窗口起点为前日 18:00；周一为上周五 21:00"


# ---------------------------------------------------------------- 工具
def http_get(url, referer="https://www.eastmoney.com/", timeout=25):
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Referer": referer,
                      "Accept": "application/json, text/plain, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def parse_dt(s):
    """'2026-12-04 10:54:53' → datetime；失败返回 None"""
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(s.strip(), f)
        except (ValueError, AttributeError):
            continue
    return None


def window_range(kind, now=None):
    """返回该刊窗口的 (start, end)。窗口未开始时 start > end（区间倒挂）。"""
    now = now or datetime.now()
    start_s, end_s = WINDOWS[kind]
    sh, sm = (int(x) for x in start_s.split(":"))
    eh, em = (int(x) for x in end_s.split(":"))
    end = now.replace(hour=eh, minute=em, second=0, microsecond=0)
    start = now.replace(hour=sh, minute=sm, second=0, microsecond=0)
    if kind == "早报":
        # 起点在前一日；周一特例为上周五 21:00（覆盖整个周末）
        if now.weekday() == 0:
            start = (now - timedelta(days=3)).replace(
                hour=21, minute=0, second=0, microsecond=0)
        else:
            start = (now - timedelta(days=1)).replace(
                hour=sh, minute=sm, second=0, microsecond=0)
    if end > now:
        end = now
    return start, end


def in_window(dt, kind, now=None):
    """判断条目是否落在该刊窗口内。

    【2026-12-04 修复】初版只对晚报做了 `end > now → end = now` 的裁剪，
    于是窗口未开始时（如 07:20 跑 --kind 晚报）start(12:30) > end(07:20)，
    区间倒挂 → 全部条目判为窗口外 → **静默返回 0 条**。
    调用方会以为"今天晚报时段没有新闻"，实际是窗口根本还没到。
    静默失败必须消除：区间倒挂时交由 window_pending 明确提示。
    """
    if dt is None:
        return True          # 取不到时间就不拦，交给人工判断
    start, end = window_range(kind, now)
    if start > end:
        return False         # 窗口未开始；由调用方给出明确提示
    return start <= dt <= end


def in_clock(dt, win):
    """判断是否落在当日某个时钟区间（用于午盘播报）。"""
    if dt is None:
        return False
    sh, sm = (int(x) for x in win[0].split(":"))
    eh, em = (int(x) for x in win[1].split(":"))
    t = dt.hour * 60 + dt.minute
    return sh * 60 + sm <= t <= eh * 60 + em


def clean(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


# ---------------------------------------------------------------- 采集
def fetch_column(src, size=12):
    raw = http_get(LIST_API.format(cid=src["cid"], size=size),
                   referer="https://stock.eastmoney.com/")
    d = json.loads(raw)
    out = []
    for it in d.get("data", {}).get("list", []) or []:
        out.append({
            "src": src["key"], "src_name": src["name"], "level": src["level"],
            "title": clean(it.get("title")),
            "url": it.get("uniqueUrl") or ARTICLE_TPL.format(code=it.get("code")),
            "time": clean(it.get("showTime")),
            "summary": clean(it.get("summary"))[:160],
        })
    return out


def fetch_fast(size=60, since=None, pages=1, warn=None):
    """取 7×24 快讯。

    since: datetime，传入则翻页回溯到该时刻为止（不含更早）。
           不传则只取最新一页。**这是快讯源最容易被误用的地方**：
           一次请求只有约 45 分钟，不翻页就以为"今天没有政策消息"，
           实际是根本没查到。

    warn: 可调用对象，未触达 since 时以 (缺口小时数, 实际最旧时刻) 调用。
          **不传则静默**——但调用方必须传，因为静默截断比抓不到更危险：
          它让人以为"这个窗口没有快讯"，而真相是页数用完了没翻到。
    """
    out, sort_end, seen = [], "", set()
    reached = since is None
    oldest = None
    for _ in range(max(1, pages)):
        raw = http_get(FAST_API.format(size=size, sort_end=sort_end),
                       referer="https://kuaixun.eastmoney.com/")
        d = json.loads(raw).get("data", {}) or {}
        lst = d.get("fastNewsList") or []
        if not lst:
            break
        stop = False
        for it in lst:
            code = it.get("code")
            if code in seen:
                continue
            seen.add(code)
            dt = parse_dt(it.get("showTime"))
            if dt is not None:
                oldest = dt if oldest is None or dt < oldest else oldest
            if since and dt and dt < since:
                stop = True
                continue
            summ = clean(it.get("summary"))
            # 快讯标题常是「【标题】正文」，脱掉方括号取标题
            title = clean(it.get("title")) or summ[:40]
            out.append({
                "src": "快讯", "src_name": "7×24 小时重要财经资讯", "level": "S",
                "title": title,
                "url": ARTICLE_TPL.format(code=code) if code else "",
                "time": clean(it.get("showTime")),
                "summary": summ[:160],
            })
        if stop:
            reached = True
            break
        nxt = d.get("sortEnd") or ""
        if not nxt or nxt == sort_end:
            break
        sort_end = nxt
    if not reached and warn is not None and oldest is not None:
        # 缺口 = 窗口起点 — 实际翻到的最旧时刻，恒为正。
        # 【2026-12-04 实测】初版写成 (since - oldest)，在最旧条目比 since 新时
        # （翻页中途停下、尚未进入窗口区间）得到负数，告警文案会自相矛盾。
        warn(abs((since - oldest).total_seconds()) / 3600.0, oldest)
    return out


def fetch_fastwin(src):
    """午盘播报：取当日 11:00—11:45 的快讯，须翻页回溯到 11:00。"""
    now = datetime.now()
    win = src["win"]
    sh, sm = (int(x) for x in win[0].split(":"))
    since = now.replace(hour=sh, minute=sm, second=0, microsecond=0)
    items = fetch_fast(size=200, since=since, pages=FAST_MAX_PAGES,
                       warn=_gap_warner("午盘播报"))
    out = []
    for it in items:
        if in_clock(parse_dt(it["time"]), win):
            it = dict(it)
            it["src"] = src["key"]
            it["src_name"] = src["name"]
            out.append(it)
    return out


def fetch_policy(src, since=None, pages=None):
    """政策速递：7×24 快讯按政策主体词过滤。

    since 缺省时回溯 12 小时——政策类消息不定时，窗口给太短会漏。
    """
    if since is None:
        since = datetime.now() - timedelta(hours=12)
    items = fetch_fast(size=200, since=since,
                       pages=pages or FAST_MAX_PAGES,
                       warn=_gap_warner("政策速递"))
    out = []
    for it in items:
        blob = it["title"] + " " + it["summary"]
        if any(k in blob for k in POLICY_KW):
            it = dict(it)
            it["src"] = src["key"]
            it["src_name"] = src["name"]
            out.append(it)
    return out


def fetch_source(src, since=None, pages=None):
    """since: 需回溯的最早时刻。快讯类源据此翻页，列表类源忽略。
    pages: 快讯类源翻页上限；不传时按 since 自动取（无 since 只取 1 页）。
    """
    k = src["kind"]
    if k == "column":
        return fetch_column(src)
    if k == "fast":
        return fetch_fast(size=200, since=since,
                          pages=pages or (FAST_MAX_PAGES if since else 1),
                          warn=_gap_warner("7×24 快讯"))
    if k == "fastwin":
        return fetch_fastwin(src)
    if k == "policy":
        return fetch_policy(src, since=since, pages=pages)
    raise ValueError("未知源类型：%s" % k)


# 未触达回溯起点的告警收集器。
# 放在模块级而非 main() 局部，是为了让 fetch_fast 的 warn 回调
# 不必层层传参——三个快讯类源（快讯/午盘/政策）都要能报。
_GAPS = []


def _gap_warner(tag):
    def _w(gap_h, oldest):
        _GAPS.append((tag, gap_h, oldest))
    return _w


def window_since(kind, now=None):
    """快讯类源的回溯起点（= 本刊窗口起点）。

    列表类源（早餐/晚间/公告/联播/利好）本身按日更新，不受此影响。

    【2026-12-04】起点直接取 window_range()，不再单独维护一份 FAST_SINCE 映射——
    两处各算一次窗口起点，正是 draftcheck 口径分家三连的同型错误：
    改了一处忘了另一处，就会出现"抓的起点"与"筛的起点"不一致。
    周一特例（回溯到上周五 21:00）也由此自动覆盖。
    """
    if not kind:
        return None
    return window_range(kind, now)[0]


# ---------------------------------------------------------------- 输出
LEVEL_TAG = {"L": "线索源·须回溯", "S": "可作来源"}


def dedup(items):
    """跨源去重：同一条快讯可能同时命中「午盘播报」「7×24」「政策速递」。

    保留首次出现的源（按 SOURCES 顺序，专门的源优先于通用快讯），
    其余源名记入 also 字段，输出时标注「亦见于」，避免读者以为
    这条被三个来源交叉印证过——**那不是三个独立来源，是同一页快讯**。
    """
    order = {s["key"]: i for i, s in enumerate(SOURCES)}
    best, also = {}, {}
    for it in items:
        u = it.get("url") or it["title"]
        if u not in best:
            best[u] = it
            also[u] = []
        elif order.get(it["src"], 99) < order.get(best[u]["src"], 99):
            also[u].append(best[u]["src"])
            best[u] = it
        else:
            also[u].append(it["src"])
    out = []
    for u, it in best.items():
        it = dict(it)
        it["also"] = also[u]
        out.append(it)
    return out


def render(items, kind, show_all):
    if not items:
        print("（无条目）")
        return
    # 按源分组，组内按时间倒序
    order = [s["key"] for s in SOURCES]
    by = {}
    for it in items:
        by.setdefault(it["src"], []).append(it)
    for key in order:
        if key not in by:
            continue
        rows = sorted(by[key], key=lambda x: x["time"], reverse=True)
        src = SRC_BY_KEY[key]
        print("\n■ %s　｜%s　｜%s"
              % (src["name"], src["when"], LEVEL_TAG[src["level"]]))
        print("  %s" % src["note"])
        for i, it in enumerate(rows, 1):
            print("  %2d. %s　【%s】" % (i, it["title"][:52], it["time"][5:16]))
            if it.get("summary") and it["summary"] != it["title"]:
                print("      %s" % it["summary"][:100])
            print("      %s" % it["url"])
            if it.get("also"):
                names = "、".join(SRC_BY_KEY[k]["key"] for k in it["also"]
                                 if k in SRC_BY_KEY)
                print("      （亦见于 %s——同一页快讯，非独立来源）" % names)
    if kind and not show_all:
        print("\n窗口：%s %s—%s" % (kind, *WINDOWS[kind]))


def window_pending(src, now=None):
    """时钟窗口源是否尚未结束。午盘播报 11:45 才结束，此前为空属正常。"""
    if src["kind"] != "fastwin":
        return False
    now = now or datetime.now()
    eh, em = (int(x) for x in src["win"][1].split(":"))
    return now.hour * 60 + now.minute < eh * 60 + em


def kind_pending(kind, now=None):
    """该刊窗口是否尚未开始。

    【2026-12-04 新增】窗口未开始时 in_window 必然全判 False，
    初版会静默输出"（无条目）"，与"确实没有新闻"无法区分。
    例：07:20 跑 --kind 晚报 → 0 条，但真相是窗口 12:30 才开始。
    """
    if not kind:
        return False
    start, end = window_range(kind, now)
    return start > end


def probe():
    """逐源连通性自检：任一源取不到即返回 1。

    午盘播报在 11:45 之前为空属正常（窗口未结束），不算失败——
    否则每天上午跑自检都会误报一个"坏源"。
    """
    now = datetime.now()
    bad = 0
    print("东财信源连通性自检　emfeed.py %s" % VERSION)
    print("当前 %s" % now.strftime("%Y-%m-%d %H:%M"))
    print("-" * 66)
    for src in SOURCES:
        try:
            items = fetch_source(src)
            n = len(items)
            newest = items[0]["time"] if items else "-"
            if n:
                flag = "OK "
            elif window_pending(src, now):
                flag = "待窗"
            else:
                flag = "空 "
                bad += 1
            print("%s %-6s %-34s %3d 条　最新 %s"
                  % (flag, src["key"], src["name"][:32], n, newest))
        except Exception as e:
            bad += 1
            print("ERR %-6s %-34s %s" % (src["key"], src["name"][:32], e))
    print("-" * 66)
    print("八源全部可达" if not bad else "有 %d 个源取不到" % bad)
    return 1 if bad else 0


def main(argv):
    ap = argparse.ArgumentParser(
        prog="emfeed.py",
        description="东方财富八个专栏信源采集（%s）" % VERSION)
    ap.add_argument("--kind", choices=list(WINDOWS), help="按刊别时间窗筛选")
    ap.add_argument("--source", action="append", choices=list(SRC_BY_KEY),
                    help="只看指定源，可重复")
    ap.add_argument("--all", action="store_true", help="八源全列，不筛时间")
    ap.add_argument("--limit", type=int, default=12, help="每源最多条数")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--probe", action="store_true", help="逐源连通性自检")
    ap.add_argument("--list", action="store_true", help="列出八源定义")
    args = ap.parse_args(argv)

    if args.list:
        for s in SOURCES:
            print("%-6s %-34s %-22s %s"
                  % (s["key"], s["name"], s["when"], LEVEL_TAG[s["level"]]))
        return 0

    if args.probe:
        return probe()

    keys = args.source or [s["key"] for s in SOURCES]
    if args.all and args.kind:
        print("--all 与 --kind 互斥：--all 表示不筛时间", file=sys.stderr)
        return 2

    # 窗口未开始就别白跑一遍网络请求——直接说清楚。
    if kind_pending(args.kind):
        st, _ = window_range(args.kind)
        print("⚠️ %s窗口尚未开始（起点 %s，当前 %s）——现在采不到该时段内容。"
              % (args.kind, st.strftime("%m-%d %H:%M"),
                 datetime.now().strftime("%m-%d %H:%M")), file=sys.stderr)
        print("   这不是「没有新闻」，是窗口还没到。请改用对应刊别，或到点再跑。",
              file=sys.stderr)
        return 2

    # 快讯类源必须按窗口回溯，否则只拿到最近 45 分钟
    since = window_since(args.kind) if args.kind else None
    del _GAPS[:]
    items, failed = [], []
    for k in keys:
        try:
            items.extend(fetch_source(SRC_BY_KEY[k], since=since))
        except Exception as e:
            failed.append((k, str(e)))

    # 顺序很重要：**先筛窗口，再去重，最后才截 limit**。
    # 【2026-12-04 实测缺陷】初版在取源后就按 limit 截断，早报窗口内
    # 2185 条快讯全部被丢在窗口外，一条都没进结果——因为快讯最新几条
    # 永远是当日上午的，而早报窗口终点是 08:00。截断发生在过滤之前，
    # 等于按"最新"取样，与"窗口内"取样是两回事。
    if args.kind:
        items = [it for it in items if in_window(parse_dt(it["time"]), args.kind)]
    items = dedup(items)

    if not args.all:
        # limit 按源均分前先保证每源至少保留，组内按时间倒序取最新
        keep, cnt = [], {}
        for it in sorted(items, key=lambda x: x["time"], reverse=True):
            c = cnt.get(it["src"], 0)
            if c < args.limit:
                keep.append(it)
                cnt[it["src"]] = c + 1
        items = keep

    if args.json:
        print(json.dumps({"kind": args.kind, "count": len(items),
                          "items": items, "failed": failed,
                          "gaps": [{"src": t, "gap_hours": round(g, 2),
                                    "oldest": o.strftime("%Y-%m-%d %H:%M")}
                                   for t, g, o in _GAPS]},
                         ensure_ascii=False, indent=2))
    else:
        if failed:
            for k, e in failed:
                print("取源失败：%s　%s" % (k, e), file=sys.stderr)
        if _GAPS:
            print("\n" + "!" * 66, file=sys.stderr)
            print("⚠️ 回溯未触达窗口起点——下列源的数据**没抓全**，不是没有：",
                  file=sys.stderr)
            for t, g, o in _GAPS:
                print("   %s：翻到 %s 就停了，距窗口起点还差 %.1f 小时"
                      % (t, o.strftime("%m-%d %H:%M"), g), file=sys.stderr)
            print("   处理：调大 FAST_MAX_PAGES，或缩小 --kind 窗口。", file=sys.stderr)
            print("   **不得据此判断「该窗口没有快讯」。**", file=sys.stderr)
            print("!" * 66, file=sys.stderr)
        render(items, args.kind, args.all)
        print("\n合计 %d 条" % len(items))
    # 未触达回溯起点属实质失败：数据不全却返回 0，会让下游误判"已采全"。
    return 1 if (failed or _GAPS) else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
