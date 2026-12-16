# -*- coding: utf-8 -*-
import io, re, urllib.request

ids = [
    "202612073948738537",  # 全球AI大模型周调用量
    "202612073948782413",  # 小米18定档
    "202612073948785323",  # ?
    "202612073948783563",  # 中行二级资本债
]
for i in ids:
    u = "https://finance.eastmoney.com/a/%s.html" % i
    try:
        rq = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        h = urllib.request.urlopen(rq, timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        print(i, "ERR", e); continue
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    print("=" * 60)
    print(i, (t.group(1).strip() if t else "NO TITLE"))
    m = re.findall(r"（文章来源：([^）]{2,30})）", h)
    m2 = re.findall(r'"media"\s*:\s*"([^"]{1,30})"', h)
    print("作者:", set(m) or set(m2) or "未标注")
    ps = re.findall(r"<p[^>]*>(.*?)</p>", h, re.S)
    body = "".join(re.sub(r"<[^>]+>", "", p) for p in ps if len(p) > 20)
    body = re.sub(r"\s+", " ", body)
    print(body[:700])