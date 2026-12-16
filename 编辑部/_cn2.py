import json, urllib.request, urllib.parse, sys, time

def q(kw, day='2026-12-06~2026-12-06', n=30):
    data = urllib.parse.urlencode({
        'pageNum': '1', 'pageSize': str(n), 'column': 'szse', 'tabName': 'fulltext',
        'plate': '', 'stock': '', 'searchkey': kw, 'secDate': day,
        'category': '', 'trade': '', 'seDate': '', 'sortName': '', 'sortType': '',
        'isHLtitle': 'true'}).encode()
    req = urllib.request.Request('http://www.cninfo.com.cn/new/hisAnnouncement/query', data=data,
                                 headers={'User-Agent': 'Mozilla/5.0',
                                          'Referer': 'http://www.cninfo.com.cn/new/commonUrl?url=disclosure/list/notice',
                                          'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                                          'X-Requested-With': 'XMLHttpRequest'})
    return json.loads(urllib.request.urlopen(req, timeout=20).read().decode())

for kw in sys.argv[1:]:
    try:
        r = q(kw)
        anns = r.get('announcements') or []
        print('##', kw, 'total', r.get('totalAnnouncement'))
        for a in anns[:8]:
            t = (a.get('announcementTitle') or '').replace('<em>', '').replace('</em>', '')
            print('   ', t, '| http://static.cninfo.com.cn/' + (a.get('adjunctUrl') or ''))
    except Exception as e:
        print('##', kw, 'ERR', e)
    time.sleep(0.4)