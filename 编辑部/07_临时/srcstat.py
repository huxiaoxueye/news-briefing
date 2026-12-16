# -*- coding: utf-8 -*-
"""统计归档稿件中各域名/标注媒体的真实使用频次。"""
import os, re, glob, collections, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.path.join(ROOT, "05_归档")

# 匹配 markdown 链接 [标注名](url)
LINK_RE = re.compile(r"\[([^\]\|]{1,40})\]\((https?://[^\)\s]+)\)")

dom_cnt = collections.Counter()
dom_label = collections.defaultdict(collections.Counter)
label_cnt = collections.Counter()
files = []

for sub in ("2026-11", "2026-12"):
    d = os.path.join(ARCH, sub)
    if not os.path.isdir(d):
        continue
    for f in sorted(glob.glob(os.path.join(d, "*.md"))):
        files.append(f)

total_links = 0
for f in files:
    txt = open(f, encoding="utf-8").read()
    for label, url in LINK_RE.findall(txt):
        total_links += 1
        try:
            host = urllib.parse.urlparse(url).netloc.lower()
        except Exception:
            host = "?"
        if host.startswith("www."):
            host = host[4:]
        dom_cnt[host] += 1
        dom_label[host][label] += 1
        label_cnt[label] += 1

print("稿件数 %d　链接总数 %d　域名数 %d" % (len(files), total_links, len(dom_cnt)))
print()
print("=== 域名 TOP 40 ===")
for host, n in dom_cnt.most_common(40):
    pct = n / total_links * 100
    labs = "/".join("%s:%d" % kv for kv in dom_label[host].most_common(2))
    print("%-34s %5d  %5.1f%%   %s" % (host, n, pct, labs))

print()
print("=== 标注媒体名 TOP 30 ===")
for lab, n in label_cnt.most_common(30):
    print("%-20s %5d  %5.1f%%" % (lab, n, n / total_links * 100))

print()
print("=== 长尾：只出现 1 次的域名数 ===")
once = [h for h, n in dom_cnt.items() if n == 1]
print("%d 个域名仅出现 1 次，合计 %d 条" % (len(once), len(once)))
