import urllib.request, urllib.parse, json, datetime

def list_ann(name, days=('12-10', '12-11')):
    base = ('http://www.cninfo.com.cn/new/fulltextSearch/full?searchkey=' + urllib.parse.quote(name) +
            '&sdate=&edate=&isfulltext=false&sortName=nothing&sortType=desc&pageNum=1&pageSize=50')
    req = urllib.request.Request(base, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json',
                                                'Referer': 'http://www.cninfo.com.cn/'})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore'))
    for a in (d.get('announcements') or []):
        tt = a['announcementTitle'].replace('<em>', '').replace('</em>', '')
        t = datetime.datetime.fromtimestamp(a['announcementTime'] / 1000)
        if t.strftime('%m-%d') in days:
            print(name, t.strftime('%m-%d %H:%M'), a['secCode'], tt[:46], '|',
                  'http://static.cninfo.com.cn/finalpage/%s/%s.PDF' % (t.strftime('%Y-%m-%d'), a['adjunctUrl'].split('/')[-1].replace('.PDF', '')))

for n in ['中远海控', '中远海发', '澜起科技', '百度集团', '大唐发电', '天奈科技']:
    print('=====', n)
    try:
        list_ann(n)
    except Exception as e:
        print('ERR', e)