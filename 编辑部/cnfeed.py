#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
巨潮公告自动化  cnfeed.py  v1.0  （2026-12-04 措施 47）
================================================
把「公告以交易所原文为准」从一句制度变成一条命令：
按刊别窗口拉巨潮公告 → 重要性词表初筛 → 直接给 **PDF 原文直链**。

为什么需要这个工具
----------------------------------------------------------------
《信源库》4.3 写「公告速递须回溯巨潮资讯或交易所公告原文」，
三刊 Prompt 写「公告以交易所原文为准」。但 35 篇稿件实际只引用
**13 条**巨潮 PDF，而巨潮单日约 **2561 条**公告。
手搜不可能覆盖——这正是「必采九类⑧ 重要公司动态」漏采的根因。

本工具输出 PDF 直链，天然满足「以原文为准」，**不必再回溯**：
媒体转述可能把"拟收购"写成"已收购"、把金额写错，
而 PDF 是法定披露原文，一字不差。

接口实测硬事实（2026-12-04 逐项验证，勿凭印象改）
----------------------------------------------------------------
| 事实 | 实测结果 | 影响 |
|---|---|---|
| `column` 参数 | szse/sse/bj 返回**完全相同**结果（total 均 2561） | **不可用来分市场**，该参数在 tabName=fulltext 下无效 |
| `pageSize` | 传 30/50/100 一律返回 30 条 | **硬上限 30**，页数必须按 30 估算 |
| `pageNum` | 分页有效 | 初测误判为无效，是连续请求的缓存假象 |
| `searchkey` | 服务端过滤有效（回购 284、重大资产重组 10、中标 4） | 用它做初筛，避免翻 86 页 |
| 返回标题 | 带 `<em>` 高亮标签 | **必须清洗**，否则标题里带 HTML |
| `announcementTime` | 毫秒时间戳；**5 页 150 条中 142 条为 00:00（94.7%）** | **时间精度降级**，见下 |
| `adjunctUrl` | 相对路径，拼 `static.cninfo.com.cn` 得 PDF 直链 | 实测 200 + `%PDF-` 魔数 |

【最重要的设计约束：时间精度降级】
94.7% 的公告时间戳只有**日期精度**（00:00:00）。
若把它当精确时刻写进稿件，读者会以为"这条公告是 00:00 发布的"——那是假的。
因此：
  · 有时刻的条目 → time 给到分钟（`2026-12-04 11:39`）
  · 仅日期精度的条目 → time **只给日期**（`2026-12-04`）并打 `date_only` 标记
**绝不把 00:00 补成"00:00 发布"**。宁可少写一个时刻，不可写一个假时刻。

这也意味着：巨潮**无法**按刊别时间窗做精确到小时的筛选。
本工具按**日期区间**取（跨日，因为公告常在次日披露前一日事项），
窗口内的精确时刻判断交由人工结合 PDF 内的落款日期。

用法
----------------------------------------------------------------
  python cnfeed.py                      # 默认午报窗
  python cnfeed.py --kind 早报           # 早报窗（周一自动回溯至上周五）
  python cnfeed.py --date 2026-12-03~2026-12-04   # 手工指定区间
  python cnfeed.py --kw 回购 --kw 中标    # 只看指定关键词
  python cnfeed.py --code 002108         # 只看某家公司
  python cnfeed.py --all                 # 不筛关键词，列全部（须配 --date）
  python cnfeed.py --limit 20
  python cnfeed.py --json                # 机器可读
  python cnfeed.py --probe               # 连通性与词表命中率自检

返回码
----------------------------------------------------------------
  0 正常；1 源不可达；2 参数错误；3 翻页未取满（结果可能不全，**不可当"没有"**）
"""

import argparse
import json
import re
import sys
import time as _time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

VERSION = "v1.0"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

QUERY_API = "http://www.cninfo.com.cn/new/hisAnnouncement/query"
TOPS_API = "http://www.cninfo.com.cn/new/information/topSearch/detailOfQuery"
REFERER = "http://www.cninfo.com.cn/"
PDF_BASE = "http://static.cninfo.com.cn/"

# 【实测硬上限】传 30/50/100 一律返回 30 条。
# 页数必须按这个值估算，不能按调用方传入的 pageSize 估算——
# 否则会以为"一次能拿 100 条"，实际只拿 30 条且不告警。
PAGE_SIZE = 30

# 单次运行最多翻多少页。2561 条 → 86 页，按 0.35 秒/页约 30 秒。
# 给足余量，超出则告警而非静默截断。
MAX_PAGES = 100

# ---------------------------------------------------------------- 返回码
RC_OK = 0
RC_UNREACHABLE = 1
RC_BADARG = 2
RC_INCOMPLETE = 3

# ---------------------------------------------------------------- 关键词词表
# 【2026-12-04 实测校准】词表不是照抄制度术语，是逐词实测命中率后定的。
# 实测 0 命中的死词已剔除——留着它们会让人以为"今天没有这类公告"，
# 而真相是词表写错了，不是市场没发。
#   剔除：控制权变更(0)、业绩快报(0)、警示函(0)、要约收购(0)
#   保留：实际控制人(20)、重大资产重组(10)、回购(284)、中标(4)
IMPORTANT_KW = [
    "重大资产重组", "重组", "实际控制人", "收购",
    "定增", "非公开发行", "可转债",
    "回购", "增持", "分红",
    "业绩预告", "股权激励",
    "中标", "预中标", "重大合同",
    "诉讼", "处罚", "立案", "退市", "停牌", "减持",
]

# 分类规则：按标题归入必采九类⑧的子类，便于人工按类扫掠。
# 顺序即优先级，先命中先归。
CATS = [
    ("重组并购", ["重大资产重组", "重组", "收购", "实际控制人"]),
    ("再融资", ["定增", "非公开发行", "可转债"]),
    ("回购增持", ["回购", "增持", "减持", "股权激励"]),
    ("分红", ["分红"]),
    ("业绩", ["业绩预告"]),
    ("重大合同", ["中标", "预中标", "重大合同"]),
    ("诉讼处罚", ["诉讼", "处罚", "立案", "退市"]),
    ("停复牌", ["停牌"]),
]


# ---------------------------------------------------------------- 时间精度
def date_only(ts_ms):
    """毫秒时间戳是否只有日期精度（即落在 00:00:00）。

    实测 94.7% 的公告如此。这类条目**不能**给时刻——
    给一个 00:00 等于编造了一个不存在的发布时刻。
    """
    if not ts_ms:
        return False
    dt = datetime.fromtimestamp(int(ts_ms) / 1000)
    return dt.hour == 0 and dt.minute == 0 and dt.second == 0


def clean_title(s):
    """剥掉 searchkey 返回的 <em> 高亮标签，并压缩空白。

    searchkey 命中时标题里会插入 <em>…</em>，直接用会把 HTML 写进稿件。
    """
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", "", str(s))
    return re.sub(r"\s+", " ", s).strip()


def pdf_url(adjunct):
    """adjunctUrl → PDF 原文直链。已是全 URL 则原样返回。"""
    if not adjunct:
        return ""
    a = str(adjunct).strip()
    if a.startswith("http://") or a.startswith("https://"):
        return a
    return PDF_BASE + a.lstrip("/")


def classify(title):
    """按标题归类，用于按类扫掠。"""
    t = title or ""
    for cat, kws in CATS:
        for kw in kws:
            if kw in t:
                return cat
    return "其他"


def norm_item(raw):
    """接口原始条目 → 统一结构。"""
    ts = raw.get("announcementTime")
    only_date = date_only(ts)
    if ts:
        dt = datetime.fromtimestamp(int(ts) / 1000)
        t = dt.strftime("%Y-%m-%d") if only_date else dt.strftime("%Y-%m-%d %H:%M")
    else:
        t = ""
    title = clean_title(raw.get("announcementTitle"))
    return {
        "id": str(raw.get("announcementId") or ""),
        "code": str(raw.get("secCode") or "").strip(),
        "name": clean_title(raw.get("secName")),
        "title": title,
        "time": t,
        "date_only": only_date,
        "url": pdf_url(raw.get("adjunctUrl")),
        "cat": classify(title),
        "kw": "",
    }


# ---------------------------------------------------------------- 窗口
# 【措施 43 的同型错误防线】日期区间只有 se_date_range() 一个出处。
# 不要另建一份"各刊回溯起点"映射——抓的起点与筛的起点各算一遍，
# 改一处忘另一处，就会产生没有任何一刊负责的盲区。
def se_date_range(kind, now=None):
    """刊别 → 巨潮 seDate 区间字符串（YYYY-MM-DD~YYYY-MM-DD）。

    公告常在**次日**披露前一日事项，且 94.7% 只有日期精度，
    所以区间一律取「前一日 ~ 当日」，不做小时级裁剪。
    周一早报须回溯至上周五（跨周末三天）。
    """
    if kind not in ("早报", "午报", "晚报"):
        return None
    now = now or datetime.now()
    end = now.date()
    if kind == "早报" and now.weekday() == 0:
        start = (now - timedelta(days=3)).date()   # 上周五
    else:
        start = (now - timedelta(days=1)).date()
    return "%s~%s" % (start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d"))


# ---------------------------------------------------------------- 翻页完整性
def pages_needed(total):
    """按实测硬上限 PAGE_SIZE 估算页数（向上取整）。"""
    if not total or total <= 0:
        return 0
    return (int(total) + PAGE_SIZE - 1) // PAGE_SIZE


def incomplete(total, got):
    """是否未取满。未取满绝不能当"没有"——必须告警并返回非零。"""
    if not total or total <= 0:
        return False
    return int(got) < int(total)


# ---------------------------------------------------------------- 网络
def _post(params, timeout=30, retries=2):
    body = {
        "pageNum": 1, "pageSize": PAGE_SIZE, "column": "szse",
        "tabName": "fulltext", "sortName": "", "sortType": "",
        "isHLtitle": "true",
    }
    body.update(params)
    data = urllib.parse.urlencode(body).encode()
    last = None
    for i in range(retries + 1):
        try:
            req = urllib.request.Request(
                QUERY_API, data=data,
                headers={"User-Agent": UA, "Referer": REFERER,
                         "Content-Type":
                             "application/x-www-form-urlencoded; charset=UTF-8",
                         "X-Requested-With": "XMLHttpRequest",
                         "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8", "ignore"))
        except Exception as e:      # noqa: BLE001
            last = e
            if i < retries:
                _time.sleep(0.8 * (i + 1))
    raise last


def resolve_stock(code):
    """裸股票代码 → 巨潮 stock 参数「代码,orgId」。

    【2026-12-06 修复】此前 --code 直接把裸代码传给接口，接口一律返回 0 条。
    实测巨潮 stock 参数必须是「代码,orgId」配对；且 orgId 不能按规则拼
    （天顺风能 002531 的 orgId 是 9900016748，不是 gssz0002531）。
    必须以 topSearch 接口查得的 orgId 为准，不可臆造。
    """
    code = str(code or "").strip()
    if not code:
        return None
    # 已是「代码,orgId」形式则原样使用
    if "," in code:
        return code

    body = urllib.parse.urlencode({
        "keyWord": code, "maxNum": 10, "maxSecNum": 10,
    }).encode()
    for i in range(3):
        try:
            req = urllib.request.Request(
                TOPS_API, data=body,
                headers={"User-Agent": UA, "Referer": REFERER,
                         "Content-Type":
                             "application/x-www-form-urlencoded",
                         "X-Requested-With": "XMLHttpRequest",
                         "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=20) as r:
                d = json.loads(r.read().decode("utf-8", "ignore"))
            for c in d.get("keyBoardList") or []:
                if str(c.get("code")) == code and c.get("orgId"):
                    return "%s,%s" % (code, c["orgId"])
            return None
        except Exception:            # noqa: BLE001
            if i < 2:
                _time.sleep(0.8 * (i + 1))
    return None


def fetch(se_date, searchkey=None, stock=None, max_pages=None, warn=None):
    """拉取一个条件下的全部公告。

    返回 (items, total, got)。got < total 时由调用方告警。
    """
    max_pages = max_pages or MAX_PAGES
    params = {"seDate": se_date}
    if searchkey:
        params["searchkey"] = searchkey
    if stock:
        params["stock"] = stock

    items, total, got = [], 0, 0
    page = 1
    while page <= max_pages:
        d = _post(dict(params, pageNum=page))
        ann = d.get("announcements") or []
        if page == 1:
            total = int(d.get("totalRecordNum") or 0)
        if not ann:
            break
        items.extend(ann)
        got += len(ann)
        need = pages_needed(total)
        if need and page >= need:
            break
        page += 1
        _time.sleep(0.3)

    if warn is not None and incomplete(total, got):
        warn("未取满：共 %d 条，实取 %d 条（页数上限 %d）"
             % (total, got, max_pages))
    return items, total, got


def dedup(items):
    """按 announcementId 去重，同一 ID 命中的多个关键词合并记录。

    不能按标题去重：同一公司同日可能发标题相同但 ID 不同的公告。
    """
    best, order = {}, []
    for it in items:
        k = it.get("id") or it.get("url") or it.get("title")
        if k not in best:
            best[k] = dict(it)
            best[k]["kw"] = it.get("kw") or ""
            order.append(k)
        else:
            old = best[k].get("kw") or ""
            new = it.get("kw") or ""
            if new and new not in old.split("、"):
                best[k]["kw"] = (old + "、" + new) if old else new
    return [best[k] for k in order]


# ---------------------------------------------------------------- 输出
CAT_ORDER = [c for c, _ in CATS] + ["其他"]


def render(items, se_date, kws, total, got, limit=0):
    print("巨潮公告  cnfeed.py %s" % VERSION)
    print("区间：%s　｜　词表：%s"
          % (se_date, "、".join(kws) if kws else "（不筛）"))
    print("命中 %d 条" % len(items))
    if incomplete(total, got):
        print("⚠ 未取满：接口共 %d 条，实取 %d 条——结果可能不全，"
              "不可据此断言「没有」" % (total, got))
    if not items:
        print("（无条目）")
        return

    by = {}
    for it in items:
        by.setdefault(it["cat"], []).append(it)

    # 【2026-12-04 修复】limit 初版是对**全量**截断，结果 --limit 8 时
    # 命中词多的「重组并购」把名额占满，其余类别一条不显示——
    # 扫掠恰恰是按类看的，漏类比漏条更危险。
    # 现改为**每类各自限额**，并在限额时注明该类总数。
    shown = 0
    for cat in CAT_ORDER:
        if cat not in by:
            continue
        rows = sorted(by[cat], key=lambda x: (x["time"], x["code"]),
                      reverse=True)
        n_all = len(rows)
        if limit and n_all > limit:
            rows = rows[:limit]
        print("\n■ %s（%d 条%s）"
              % (cat, n_all, "，显示前 %d" % limit if limit and n_all > limit
                 else ""))
        for i, it in enumerate(rows, 1):
            tm = it["time"] + ("（仅日期）" if it["date_only"] else "")
            print("  %2d. [%s] %s　%s" % (i, it["code"], it["name"], tm))
            print("      %s" % it["title"][:70])
            print("      %s" % it["url"])
            if it.get("kw"):
                print("      命中词：%s" % it["kw"])
        shown += len(rows)
    if shown < len(items):
        print("\n（显示 %d／命中 %d 条；去掉 --limit 或加大它可看全）"
              % (shown, len(items)))

    n_only = sum(1 for it in items if it["date_only"])
    print("\n时间精度：%d/%d 条仅日期精度（%s）"
          % (n_only, len(items),
             "巨潮未提供发布时刻，已按日期标注，未补零时零分" if n_only else "全部含时刻"))
    print("公告类条目请以 PDF 原文为准；金额与股数逐字比对。")


def probe():
    """连通性 + 词表命中率自检。任一词取不到即返回 1。"""
    se = se_date_range("午报")
    print("巨潮公告连通性自检  cnfeed.py %s" % VERSION)
    print("区间：%s" % se)
    print("-" * 66)
    bad = 0
    for kw in IMPORTANT_KW:
        try:
            d = _post({"seDate": se, "searchkey": kw, "pageNum": 1})
            n = int(d.get("totalRecordNum") or 0)
            print("%s %-10s %5d 条" % ("OK " if n else "空 ", kw, n))
            _time.sleep(0.3)
        except Exception as e:      # noqa: BLE001
            bad += 1
            print("ERR %-10s %s" % (kw, e))
    print("-" * 66)
    # PDF 直链抽验：魔数必须是 %PDF-
    try:
        d = _post({"seDate": se, "searchkey": "回购", "pageNum": 1})
        ann = d.get("announcements") or []
        if ann:
            u = pdf_url(ann[0].get("adjunctUrl"))
            req = urllib.request.Request(u, headers={"User-Agent": UA,
                                                     "Referer": REFERER})
            with urllib.request.urlopen(req, timeout=30) as r:
                magic = r.read(5)
            ok = magic == b"%PDF-"
            if not ok:
                bad += 1
            print("%s PDF 直链抽验 %s → %s"
                  % ("OK " if ok else "ERR", u, magic))
    except Exception as e:          # noqa: BLE001
        bad += 1
        print("ERR PDF 直链抽验 %s" % e)
    print("-" * 66)
    print("词表与 PDF 直链全部可达" if not bad else "有 %d 项异常" % bad)
    return RC_UNREACHABLE if bad else RC_OK


def main(argv):
    ap = argparse.ArgumentParser(
        prog="cnfeed.py",
        description="巨潮公告自动化（%s）" % VERSION)
    ap.add_argument("--kind", choices=["早报", "午报", "晚报"],
                    default="午报", help="按刊别窗口取日期区间")
    ap.add_argument("--date", help="手工指定区间 YYYY-MM-DD~YYYY-MM-DD")
    ap.add_argument("--kw", action="append", help="只看指定关键词，可重复")
    ap.add_argument("--code", help="只看某家公司（代码）")
    ap.add_argument("--all", action="store_true", help="不筛关键词，列全部")
    ap.add_argument("--limit", type=int, default=0,
                    help="**每类**最多输出条数（0=不限）；按类限额，避免大类占满名额")
    ap.add_argument("--max-pages", type=int, default=MAX_PAGES)
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--probe", action="store_true", help="连通性与词表自检")
    ap.add_argument("--list", action="store_true", help="列出词表与分类")
    args = ap.parse_args(argv)

    if args.list:
        for cat, kws in CATS:
            print("%-8s %s" % (cat, "、".join(kws)))
        print("%-8s %s" % ("其他", "（无匹配）"))
        print("\n词表（%d 个）：%s" % (len(IMPORTANT_KW), "、".join(IMPORTANT_KW)))
        return RC_OK

    if args.probe:
        return probe()

    if args.date and not re.fullmatch(r"\d{4}-\d{2}-\d{2}~\d{4}-\d{2}-\d{2}",
                                      args.date):
        print("--date 格式须为 YYYY-MM-DD~YYYY-MM-DD", file=sys.stderr)
        return RC_BADARG

    se = args.date or se_date_range(args.kind)
    if not se:
        print("无法确定日期区间", file=sys.stderr)
        return RC_BADARG

    kws = args.kw or ([] if args.all else IMPORTANT_KW)
    if not kws and not args.all:
        print("未指定关键词且未加 --all", file=sys.stderr)
        return RC_BADARG

    warnings = []
    all_items, total_sum, got_sum = [], 0, 0
    try:
        if args.all or args.code:
            stock_arg = None
            if args.code:
                stock_arg = resolve_stock(args.code)
                if not stock_arg:
                    print("未查到证券代码 %s 的巨潮 orgId——"
                          "该代码可能不存在或接口不可达" % args.code,
                          file=sys.stderr)
                    return RC_BADARG
            raw, total, got = fetch(se, stock=stock_arg,
                                    max_pages=args.max_pages,
                                    warn=warnings.append)
            for r in raw:
                it = norm_item(r)
                it["kw"] = ""
                all_items.append(it)
            total_sum, got_sum = total, got
        else:
            for kw in kws:
                raw, total, got = fetch(se, searchkey=kw,
                                        max_pages=args.max_pages,
                                        warn=warnings.append)
                for r in raw:
                    it = norm_item(r)
                    it["kw"] = kw
                    all_items.append(it)
                total_sum += total
                got_sum += got
    except Exception as e:          # noqa: BLE001
        print("巨潮接口不可达：%s" % e, file=sys.stderr)
        return RC_UNREACHABLE

    items = dedup(all_items)

    if args.json:
        print(json.dumps({
            "version": VERSION, "se_date": se, "keywords": kws,
            "count": len(items), "total": total_sum, "got": got_sum,
            "incomplete": incomplete(total_sum, got_sum),
            "warnings": warnings, "items": items,
        }, ensure_ascii=False, indent=2))
    else:
        render(items, se, kws, total_sum, got_sum, args.limit)

    if warnings:
        return RC_INCOMPLETE
    return RC_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
