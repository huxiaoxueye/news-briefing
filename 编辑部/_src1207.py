import re,urllib.request
ids=["3948746097","3948774292","3948734031","3948762028","3948772696","3948730828","3948765467","3948760460","3948762565","3948763157","3948782982","3948783144","3948760281","3948780283","3948714323","3948763790"]
for i in ids:
    u="https://finance.eastmoney.com/a/20261207"+i+".html"
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=15).read().decode('utf-8','ignore')
        m=re.search(r'（文章来源：([^）]{2,20})）',h)
        t=re.search(r'<title>(.*?)</title>',h)
        print(i, m.group(1) if m else 'NA', '|', (t.group(1)[:45] if t else ''))
    except Exception as e:
        print(i,'ERR',e)
