# -*- coding: utf-8 -*-
"""第二轮：从归档稿件抽真实正文链接，测正文页速度与可用性。

首页快 ≠ 正文页可用。首页 200 也可能是反爬空壳页。
本轮只看稿件里真实引用过的链接，按域名聚合。
"""
import os, re, glob, json, time, ssl, collections, urllib.request, urllib.parse, statistics, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.path.join(ROOT, "05_归档")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

LINK_RE = re.compile(r"\[([^\]\|]{1,40})\]\((https?://[^\)\s]+)\)")

# 收集每个域名的真实正文链接
by_dom = collections.defaultdict(list)
for sub in ("2026-11", "2026-12"):
    d = os.path.join(ARCH, sub)
    if not os.path.isdir(d):
        continue
    for f in sorted(glob.glob(os.path.join(d, "*.md"))):
        txt = open(f, encoding="utf-8").read()
        for label, url in LINK_RE.findall(txt):
            host = urllib.parse.urlparse(url).netloc.lower()
            if host.startswith("www."):
                host = host[4:]
            by_dom[host].append((label, url))

# 只测稿件引用 ≥3 次的域名，每域名抽 2 条不同链接
targets = [(h, v) for h, v in by_dom.items() if len(v) >= 3]
targets.sort(key=lambda x: -len(x[1]))
targets = targets[:40]

random.seed(20261205)
print("=" * 92)
print("正文页实测：每域名抽 2 条稿件真实引用过的链接")
print("=" * 92)
print("%-26s %6s %8s %8s %7s  %s" % ("域名", "引用", "中位耗时", "中位字节", "可用率", "判定"))

rows = []
for host, items in targets:
    # 取最新（列表尾部）的 2 条
    pick = items[-2:] if len(items) >= 2 else items
    ts, sizes, oks, notes = [], [], 0, []
    for label, url in pick:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            t0 = time.perf_counter()
            with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
                body = r.read()
                code = r.getcode()
            el = time.perf_counter() - t0
            ts.append(el)
            sizes.append(len(body))
            # 可用判定：200 且字节数足够（排除反爬空壳）
            if code == 200 and len(body) > 3000:
                oks += 1
            else:
                notes.append("%s/%dB" % (code, len(body)))
        except Exception as e:
            notes.append(type(e).__name__)
        time.sleep(0.1)
    med_t = statistics.median(ts) if ts else None
    med_s = int(statistics.median(sizes)) if sizes else 0
    rate = oks / len(pick) * 100
    if med_t is None:
        verdict = "✗ 不可达"
    elif rate < 100:
        verdict = "⚠ 部分异常：" + ";".join(notes)
    elif med_t >= 2.0:
        verdict = "△ 偏慢"
    else:
        verdict = "✓"
    rows.append((host, len(items), med_t, med_s, rate, verdict))
    print("%-26s %6d %8s %8d %6.0f%%  %s" % (
        host, len(items),
        ("%.2fs" % med_t) if med_t else "失败",
        med_s, rate, verdict))

print()
print("=" * 92)
print("异常清单（需处理）")
print("=" * 92)
bad = [r for r in rows if not r[5].startswith("✓")]
if not bad:
    print("无")
for host, n, t, s, rate, v in bad:
    print("%-26s 引用%3d 条  %s" % (host, n, v))

with open("07_临时/speed_article.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
