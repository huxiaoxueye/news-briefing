# -*- coding: utf-8 -*-
import re,io,urllib.request
urls=[
"https://finance.eastmoney.com/a/202612073948746097.html",
"https://finance.eastmoney.com/a/202612073948763790.html",
"https://finance.eastmoney.com/a/202612073948762028.html",
"https://finance.eastmoney.com/a/202612073948780582.html",
"https://finance.eastmoney.com/a/202612073948770890.html",
"https://finance.eastmoney.com/a/202612073948765375.html",
"https://finance.eastmoney.com/a/202612073948780697.html",
]
for u in urls:
    try:
        req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
        h=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
        t=re.search(r'<title>(.*?)</title>',h)
        body=re.sub(r'<script.*?</script>','',h,flags=re.S)
        ps=re.findall(r'<p[^>]*>(.*?)</p>',body,flags=re.S)
        txt=' '.join(re.sub(r'<[^>]+>','',p).strip() for p in ps)
        txt=re.sub(r'\s+',' ',txt)
        print('==',u,'\nT:',t.group(1) if t else 'NA')
        print(txt[:1300],'\n')
    except Exception as e:
        print('ERR',u,e)
