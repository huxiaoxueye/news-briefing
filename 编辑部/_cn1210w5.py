import urllib.request, urllib.parse, json, datetime

def post(url, data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, headers={
        'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Referer': 'http://www.cninfo.com.cn/new/commonUrl?url=disclosure/list/notice', 'Accept': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore'))

d = post('http://www.cninfo.com.cn/new/hisAnnouncement/query', {
    'pageNum': 1, 'pageSize': 30, 'column': 'szse', 'tabName': 'fulltext',
    'stock': '601919,9900004767', 'seDate': '2026-12-10~2026-12-11', 'sortName': '', 'sortType': '',
    'isHLtitle': 'true'})
print('cnt', d.get('totalAnnouncement'))
for a in (d.get('announcements') or []):
    tt = a['announcementTitle'].replace('<em>', '').replace('</em>', '')
    t = datetime.datetime.fromtimestamp(a['announcementTime'] / 1000)
    print('  ', t.strftime('%m-%d %H:%M'), a['secCode'], tt[:60], '|',
          'http://static.cninfo.com.cn/finalpage/%s/%s.PDF' % (t.strftime('%Y-%m-%d'), a['adjunctUrl'].split('/')[-1].replace('.PDF', '')))

# 用 searchkey 精准公司名 + 无日期过滤，检查当日所有中远海控公告
base = ('http://www.cninfo.com.cn/new/fulltextSearch/full?searchkey=' + urllib.parse.quote('中远海控') +
        '&sdate=&edate=&isfulltext=false&sortName=nothing&sortType=desc&pageNum=1&pageSize=50')
req = urllib.request.Request(base, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json',
                                            'Referer': 'http://www.cninfo.com.cn/'})
d2 = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore'))
print('search total', d2.get('totalAnnouncement'))
for a in (d2.get('announcements') or [])[:12]:
    tt = a['announcementTitle'].replace('<em>', '').replace('</em>', '')
    t = datetime.datetime.fromtimestamp(a['announcementTime'] / 1000)
    print('  ', t.strftime('%m-%d %H:%M'), a['secCode'], tt[:60])