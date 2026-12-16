import urllib.request, urllib.parse, json, datetime

def post(url, data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, headers={
        'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Referer': 'http://www.cninfo.com.cn/new/commonUrl?url=disclosure/list/notice', 'Accept': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore'))

for code in ['601919', '601866', '601991', '688008']:
    d = post('http://www.cninfo.com.cn/new/hisAnnouncement/query', {
        'pageNum': 1, 'pageSize': 30, 'column': 'szse', 'tabName': 'fulltext',
        'stock': code, 'seDate': '2026-12-10~2026-12-11', 'sortName': '', 'sortType': '',
        'isHLtitle': 'true'})
    print('=====', code, d.get('totalAnnouncement'))
    for a in (d.get('announcements') or []):
        tt = a['announcementTitle'].replace('<em>', '').replace('</em>', '')
        t = datetime.datetime.fromtimestamp(a['announcementTime'] / 1000)
        print('  ', t.strftime('%m-%d %H:%M'), a['secCode'], tt[:50], '|',
              'http://static.cninfo.com.cn/finalpage/%s/%s.PDF' % (t.strftime('%Y-%m-%d'), a['adjunctUrl'].split('/')[-1].replace('.PDF', '')))