import sys, re, html, urllib.request, concurrent.futures

def chk(u):
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        r = urllib.request.urlopen(req, timeout=12)
        t = r.read().decode('utf-8', 'ignore')
        m = re.search(r'<title>(.*?)</title>', t, re.S)
        return (u, r.status, (html.unescape(m.group(1)).strip()[:70] if m else 'NO-TITLE'))
    except Exception as e:
        return (u, 'ERR', str(e)[:60])

urls = [l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
    for u, s, t in ex.map(chk, urls):
        print(s, '|', t, '|', u)