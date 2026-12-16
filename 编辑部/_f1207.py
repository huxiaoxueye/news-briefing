# -*- coding: utf-8 -*-
import re,io,sys,urllib.request
urls=[
"https://finance.eastmoney.com/a/202612073948780283.html",
"https://finance.eastmoney.com/a/202612073948783081.html",
"https://finance.eastmoney.com/a/202612073948736174.html",
"https://finance.eastmoney.com/a/202612073948777895.html",
"https://finance.eastmoney.com/a/202612073948757786.html",
]
for u in urls:
    try:
        req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
        h=urllib.request.urlopen(req,timeout=20).read().decode('utf-8','ignore')
        t=re.search(r'<title>(.*?)</title>',h)
        print('==',u)
        print('T:',t.group(1) if t else 'NA')
        body=re.sub(r'<script.*?</script>','',h,flags=re.S)
        body=re.sub(r'<style.*?</style>','',body,flags=re.S)
        ps=re.findall(r'<p[^>]*>(.*?)</p>',body,flags=re.S)
        txt=' '.join(re.sub(r'<[^>]+>','',p).strip() for p in ps)
        txt=re.sub(r'\s+',' ',txt)
        print(txt[:1600])
    except Exception as e:
        print('ERR',u,e)
