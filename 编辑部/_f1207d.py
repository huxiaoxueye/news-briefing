# -*- coding: utf-8 -*-
import re,urllib.request
urls=[
"https://finance.eastmoney.com/a/202612073948774292.html",
"https://finance.eastmoney.com/a/202612073948754810.html",
"https://finance.eastmoney.com/a/202612073948770637.html",
"https://finance.eastmoney.com/a/202612073948743770.html",
"https://finance.eastmoney.com/a/202612073948777117.html",
"https://finance.eastmoney.com/a/202612073948772696.html",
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
        print(txt[:1000],'\n')
    except Exception as e:
        print('ERR',u,e)
