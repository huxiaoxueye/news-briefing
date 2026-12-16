# -*- coding: utf-8 -*-
"""抓 6 条候选正文摘要，核对数字与真实作者"""
import io, re, urllib.request, sys

urls = [
    ("C919", "https://finance.eastmoney.com/a/202612123953957241.html"),
    ("十五五自动驾驶", "https://finance.eastmoney.com/a/202612123953951417.html"),
    ("应用材料", "https://finance.eastmoney.com/a/202612123953958719.html"),
    ("国补居民增收", "https://finance.eastmoney.com/a/202612123953962838.html"),
    ("港股IPO", "https://finance.eastmoney.com/a/202612123953949159.html"),
    ("金租增资", "https://finance.eastmoney.com/a/202612123953965865.html"),
]

def fetch(u):
    req = urllib.request.Request(u, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
        "Referer": "https://finance.eastmoney.com/",
    })
    raw = urllib.request.urlopen(req, timeout=30).read()
    for enc in ("utf-8", "gbk", "gb18030"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", "ignore")

for name, u in urls:
    try:
        h = fetch(u)
    except Exception as e:
        print("=== %s FAIL %s" % (name, e)); continue
    title = re.search(r"<title>(.*?)</title>", h, re.S)
    body = re.search(r'id="ContentBody"[^>]*>(.*?)</div>', h, re.S)
    if not body:
        body = re.search(r'class="txtinfos"[^>]*>(.*?)</div>', h, re.S)
    txt = ""
    if body:
        txt = re.sub(r"<[^>]+>", "", body.group(1))
        txt = re.sub(r"\s+", " ", txt).strip()
    # 作者/来源
    src = re.findall(r'(?:来源|作者)[：:]\s*([^<\s]{2,20})', h)
    print("=== %s" % name)
    print("TITLE:", (title.group(1).strip() if title else "?")[:80])
    print("SRC:", src[:4])
    print("BODY:", txt[:600])
    print()
