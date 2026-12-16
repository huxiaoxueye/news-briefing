import urllib.request, re, urllib.parse, json, datetime

def title(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    h = urllib.request.urlopen(req, timeout=25).read().decode('utf-8', 'ignore')
    m = re.search(r'<title>(.*?)</title>', h, re.S)
    return m.group(1).strip() if m else 'NO TITLE'

for u in ['https://forex.eastmoney.com/a/202612103952480426.html',
          'https://finance.eastmoney.com/a/202612103952519434.html',
          'https://finance.eastmoney.com/a/202612103952516066.html',
          'https://finance.eastmoney.com/a/202612103952550230.html',
          'https://finance.eastmoney.com/a/202612103952531363.html',
          'https://finance.eastmoney.com/a/202612103952532016.html']:
    try:
        print(title(u), '|', u)
    except Exception as e:
        print('ERR', e, u)

print('=== cninfo 中远海控')
base = 'http://www.cninfo.com.cn/new/fulltextSearch/full?searchkey=' + urllib.parse.quote('中远海控') + '&sdate=&edate=&isfulltext=false&sortName=nothing&sortType=desc&pageNum=1&pageSize=30'
req = urllib.request.Request(base, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json', 'Referer': 'http://www.cninfo.com.cn/'})
d = json.loads(urllib.request.urlopen(req, timeout=25).read().decode('utf-8', 'ignore'))
for a in d['announcements']:
    tt = a['announcementTitle'].replace('<em>', '').replace('</em>', '')
    t = datetime.datetime.fromtimestamp(a['announcementTime'] / 1000)
    if t.strftime('%m-%d') == '12-10':
        print(t.strftime('%m-%d %H:%M'), a['secCode'], tt, '|', 'http://static.cninfo.com.cn/finalpage/%s/%s.PDF' % (t.strftime('%Y-%m-%d'), a['adjunctUrl'].split('/')[-1].replace('.PDF', '')))