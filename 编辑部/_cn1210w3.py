import urllib.request, urllib.parse, json, datetime

def q(name, page=1):
    base = ('http://www.cninfo.com.cn/new/fulltextSearch/full?searchkey=' + urllib.parse.quote(name) +
            '&sdate=2026-12-10&edate=2026-12-11&isfulltext=false&sortName=nothing&sortType=desc&pageNum=%d&pageSize=50' % page)
    req = urllib.request.Request(base, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json',
                                                'Referer': 'http://www.cninfo.com.cn/'})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore'))
    print(name, 'total', d.get('totalAnnouncement'), 'pages', d.get('totalpages'), 'page', page)
    for a in (d.get('announcements') or []):
        tt = a['announcementTitle'].replace('<em>', '').replace('</em>', '')
        t = datetime.datetime.fromtimestamp(a['announcementTime'] / 1000)
        print('  ', t.strftime('%m-%d %H:%M'), a['secCode'], tt[:50], '|',
              'http://static.cninfo.com.cn/finalpage/%s/%s.PDF' % (t.strftime('%Y-%m-%d'), a['adjunctUrl'].split('/')[-1].replace('.PDF', '')))

for n in ['中远海控', '船舶订造']:
    for p in (1, 2):
        try:
            q(n, p)
        except Exception as e:
            print('ERR', e)