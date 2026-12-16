# -*- coding: utf-8 -*-
import re,urllib.request
urls=[
"https://finance.eastmoney.com/a/202612073948777417.html",
"https://finance.eastmoney.com/a/202612073948743425.html",
"https://finance.eastmoney.com/a/202612073948741796.html",
"https://finance.eastmoney.com/a/202612073948777279.html",
"https://finance.eastmoney.com/a/202612073948752485.html",
"https://finance.eastmoney.com/a/202612073948776688.html",
"https://finance.eastmoney.com/a/202612073948734031.html",
"https://finance.eastmoney.com/a/202612073948755515.html",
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
        print(txt[:1100],'\n')
    except Exception as e:
        print('ERR',u,e)
