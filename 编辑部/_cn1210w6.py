import urllib.request, urllib.parse, json, datetime

def q(key):
    base = ('http://www.cninfo.com.cn/new/fulltextSearch/full?searchkey=' + urllib.parse.quote(key) +
            '&sdate=2026-12-10&edate=2026-12-11&isfulltext=false&sortName=nothing&sortType=desc&pageNum=1&pageSize=20')
    req = urllib.request.Request(base, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json',
                                                'Referer': 'http://www.cninfo.com.cn/'})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore'))
    print('==', key, d.get('totalAnnouncement'))
    for a in (d.get('announcements') or [])[:8]:
        tt = a['announcementTitle'].replace('<em>', '').replace('</em>', '')
        t = datetime.datetime.fromtimestamp(a['announcementTime'] / 1000)
        print('  ', t.strftime('%m-%d %H:%M'), a['secCode'], tt[:56], '|',
              'http://static.cninfo.com.cn/finalpage/%s/%s.PDF' % (t.strftime('%Y-%m-%d'), a['adjunctUrl'].split('/')[-1].replace('.PDF', '')))

for k in ['600886', '600370', '国投电力', '三房巷']:
    try:
        q(k)
    except Exception as e:
        print('ERR', e)