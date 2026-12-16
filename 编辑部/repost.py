#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
转载溯源  repost.py  v1.0  （2026-12-04 措施 45）
================================================================
查一件事：**标着平台名的链接，背后真正的作者是谁。**

为什么需要这个工具
----------------------------------------------------------------
全量梳理信源时发现一个系统性问题：

  35 篇稿件 2330 条链接中，news.qq.com 占 461 次（19.8%）——单一最大来源。
  而《信源库》从未收录腾讯新闻，机检却把 qq.com 映射成正规媒体「腾讯新闻」。

逐条抓取核实（40 条抽样）结果：
  · 27 条是**转载**（67.5%），真实作者被标注名抹掉——
    央视财经 / 华尔街见闻 / 北京商报 / 每日经济新闻 / 证券日报 /
    财联社 / IT之家 / 新京报 / 中国日报网 / 中国军网 / Wind万得
  · 13 条是**腾讯自采**（「新闻妹」「财经助手」），属合规正规源

危害不只是标注不准。交叉核实规则 8.2 要求「两个来源不得互相转载」——
两条都标「腾讯新闻」的链接，可能同源于一篇央视稿，却被当成双源印证。
**"两源独立"这条规则因此失效。**

机检 6i 能拦，但只能告诉你"这条有问题"，不能告诉你"该改成什么"。
本工具补上后半段：直接查出真实作者，给出可照抄的标注。

与 selfcheck 6i 的分工
----------------------------------------------------------------
    selfcheck 6i   裁判：成稿后判 B 级（需 --links 才精确）
    repost.py      导航：写作中/返工时，一键查出真实作者并给出改法

两者共用同一套判据常量（REPOST_HOST / REPOST_BARE_NAME /
TENCENT_OWN_ACCOUNTS），**不另立标准**——口径分家正是措施 39 修掉的病。

用法
----------------------------------------------------------------
  python repost.py <稿.md>              # 查该稿所有平台链接的真实作者
  python repost.py <稿.md> --fix        # 直接改写标注（先备份）
  python repost.py --url <链接>         # 查单条
  python repost.py <稿.md> --json       # 机器可读

返回码：0 无需改动；1 有转载冒充待改；2 参数错误
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from selfcheck import (REPOST_HOST, REPOST_BARE_NAME,  # noqa: E402
                       TENCENT_OWN_ACCOUNTS)

VERSION = "v1.0"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# 与 selfcheck.fetch_title 内的提取写法保持一致。
# 两路信号缺一不可：转载页有 author 字段；自采页**没有** author，
# 但 names 里出现腾讯系账号。只查 author 会把自采全部误判为转载。
AUTHOR_RE = re.compile(
    r'"author"\s*:\s*\{"@type"\s*:\s*"[^"]*"\s*,\s*"name"\s*:\s*"([^"]{1,40})"')
NAME_RE = re.compile(r'"name"\s*:\s*"([^"]{2,24})"')
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)

# 平台名 → 标注后缀。改写时保留平台信息，符合《信源库》4.1
# 「腾讯新闻转载版需标"·腾讯新闻"」的既有约定。
PLATFORM_SUFFIX = {"news.qq.com": "腾讯新闻"}


def http_get(url, timeout=25):
    """抓页面。优先 curl（与 selfcheck 验活同路径），失败返回 None。"""
    try:
        out = subprocess.run(
            ["curl", "-s", "-L", "-A", UA, "--compressed",
             "--max-time", str(timeout),
             "-H", "Accept-Language: zh-CN,zh;q=0.9", url],
            capture_output=True, timeout=timeout + 6)
        raw = out.stdout or b""
    except Exception:
        return None
    if not raw:
        return None
    for enc in ("utf-8", "gb18030"):
        try:
            cand = raw.decode(enc)
            if cand.count("\ufffd") <= 3:
                return cand
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "ignore")


def probe(url):
    """查单条链接的真实作者。

    返回 dict：
      url / author / kind / suggest / title
      kind: repost=转载；own=平台自采；unknown=取不到作者
    """
    html = http_get(url)
    if not html:
        return {"url": url, "author": None, "kind": "unknown",
                "suggest": None, "title": None, "err": "抓取失败"}

    t = TITLE_RE.search(html)
    title = re.sub(r"\s+", " ", t.group(1)).strip() if t else None

    a = AUTHOR_RE.search(html)
    if a:
        author = a.group(1).strip()
        if author in TENCENT_OWN_ACCOUNTS:
            return {"url": url, "author": author, "kind": "own",
                    "suggest": None, "title": title}
        suffix = PLATFORM_SUFFIX.get(_host(url), "")
        suggest = "%s·%s" % (author, suffix) if suffix else author
        return {"url": url, "author": author, "kind": "repost",
                "suggest": suggest, "title": title}

    names = set(NAME_RE.findall(html))
    own = names & TENCENT_OWN_ACCOUNTS
    if own:
        return {"url": url, "author": sorted(own)[0], "kind": "own",
                "suggest": None, "title": title}

    return {"url": url, "author": None, "kind": "unknown",
            "suggest": None, "title": title}


def _host(url):
    m = re.match(r"https?://([^/]+)", url)
    return m.group(1).lower() if m else ""


def scan(path):
    """扫一篇稿：找出所有「裸标平台名」的链接。"""
    with open(path, encoding="utf-8") as f:
        body = f.read()
    hits = []
    for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", body):
        nm = nm.strip()
        if not REPOST_HOST.search(u):
            continue
        if "·" in nm or "・" in nm:
            continue                      # 已标原发媒体，合规
        if not REPOST_BARE_NAME.fullmatch(nm):
            continue
        hits.append((nm, u))
    # 同链接只查一次
    seen, uniq = set(), []
    for nm, u in hits:
        if u in seen:
            continue
        seen.add(u)
        uniq.append((nm, u))
    return uniq


def fix_file(path, results):
    """按查到的作者改写标注。返回改动条数。"""
    with open(path, encoding="utf-8") as f:
        body = f.read()
    n = 0
    for r in results:
        if r["kind"] != "repost" or not r["suggest"]:
            continue
        # 只替换「裸平台名」形态，保留已带后缀的写法
        pat = re.compile(r"\[%s\]\(%s\)" % (re.escape(r["name"]),
                                            re.escape(r["url"])))
        new = "[%s](%s)" % (r["suggest"], r["url"])
        body, k = pat.subn(new, body)
        n += k
    if n:
        shutil.copy2(path, path + ".bak")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
    return n


def main(argv):
    ap = argparse.ArgumentParser(
        prog="repost.py", description="转载溯源：查平台链接的真实作者（%s）" % VERSION)
    ap.add_argument("path", nargs="?", help="成稿路径")
    ap.add_argument("--url", help="只查单条链接")
    ap.add_argument("--fix", action="store_true", help="直接改写标注（先备份）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args(argv)

    if args.url:
        r = probe(args.url)
        if args.json:
            print(json.dumps(r, ensure_ascii=False, indent=2))
        else:
            _print_one(r)
        return 1 if r["kind"] == "repost" else 0

    if not args.path:
        ap.print_help()
        return 2
    if not os.path.isfile(args.path):
        print("文件不存在：%s" % args.path, file=sys.stderr)
        return 2

    hits = scan(args.path)
    if not hits:
        print("✅ 未发现裸标平台名的链接")
        return 0

    print("发现 %d 条裸标平台名的链接，逐条核实真实作者…" % len(hits))
    print("-" * 66)
    results = []
    for i, (nm, u) in enumerate(hits, 1):
        r = probe(u)
        r["name"] = nm
        results.append(r)
        if not args.json:
            print("  %2d/%d %s" % (i, len(hits), u[-46:]), flush=True)
        time.sleep(0.2)

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print("-" * 66)
        _print_table(results)

    if args.fix:
        n = fix_file(args.path, results)
        print("\n已改写 %d 处标注（备份：%s.bak）" % (n, os.path.basename(args.path)))
        return 0

    bad = sum(1 for r in results if r["kind"] == "repost")
    if bad:
        print("\n有 %d 条转载冒充待改。核实无误后加 --fix 一键改写。" % bad)
        return 1
    print("\n✅ 全部为平台自采或已合规标注")
    return 0


def _print_one(r):
    kind = {"repost": "转载", "own": "平台自采", "unknown": "取不到作者"}[r["kind"]]
    print("链接  %s" % r["url"])
    if r.get("title"):
        print("标题  %s" % r["title"][:60])
    print("作者  %s（%s）" % (r["author"] or "—", kind))
    if r["suggest"]:
        print("建议  改标为「%s」" % r["suggest"])


def _print_table(results):
    rep = [r for r in results if r["kind"] == "repost"]
    own = [r for r in results if r["kind"] == "own"]
    unk = [r for r in results if r["kind"] == "unknown"]

    if rep:
        print("■ 转载冒充（%d 条，须改标）" % len(rep))
        for r in rep:
            print("   %s" % r["url"][-52:])
            print("      现标「%s」→ 应改「%s」"
                  % (r["name"], r["suggest"]))
    if own:
        print("\n■ 平台自采（%d 条，合规，保留）" % len(own))
        for r in own:
            print("   %s　作者 %s" % (r["url"][-52:], r["author"]))
    if unk:
        print("\n■ 取不到作者（%d 条，须人工开页确认）" % len(unk))
        for r in unk:
            print("   %s" % r["url"][-52:])
            if r.get("err"):
                print("      %s" % r["err"])


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
