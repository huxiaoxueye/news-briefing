import sys, urllib.request

urls = """http://static.cninfo.com.cn/finalpage/2026-12-07/1225710450.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710428.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710451.pdf
http://static.cninfo.com.cn/finalpage/2026-12-07/1225709740.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710443.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710438.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710427.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225709694.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225708932.PDF
http://static.cninfo.com.cn/finalpage/2026-12-05/1225710291.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710446.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710435.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225708503.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710441.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225707922.PDF
http://static.cninfo.com.cn/finalpage/2026-12-07/1225710433.PDF""".split()

OK = 0
for u in urls:
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        r = urllib.request.urlopen(req, timeout=20)
        data = r.read()
        ct = r.headers.get('Content-Type', '')
        good = r.status == 200 and b'%PDF' in data[:200]
        print(('OK ' if good else 'BAD'), r.status, ct, len(data), u)
        if good:
            OK += 1
    except Exception as e:
        print('ERR', u, e)
print('通过 %d/%d' % (OK, len(urls)))