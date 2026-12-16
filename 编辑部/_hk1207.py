# -*- coding: utf-8 -*-
import io, re, urllib.request

u = "https://finance.eastmoney.com/a/202612073948787439.html"
rq = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
h = urllib.request.urlopen(rq, timeout=25).read().decode("utf-8", "ignore")
t = re.search(r"<title>(.*?)</title>", h, re.S)
print("TITLE:", t.group(1).strip() if t else "NO TITLE")
m = re.findall(r"（文章来源：([^）]{2,30})）", h)
m2 = re.findall(r'"media"\s*:\s*"([^"]{1,30})"', h)
print("作者:", set(m) or set(m2) or "未标注")
ps = re.findall(r"<p[^>]*>(.*?)</p>", h, re.S)
body = "".join(re.sub(r"<[^>]+>", "", p) for p in ps if len(p) > 20)
print(re.sub(r"\s+", " ", body)[:600])