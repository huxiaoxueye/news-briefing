import json,urllib.request,urllib.parse,sys
def post(url,data):
    req=urllib.request.Request(url,data=urllib.parse.urlencode(data).encode(),headers={'User-Agent':'Mozilla/5.0','Content-Type':'application/x-www-form-urlencoded','Referer':'http://www.cninfo.com.cn/'})
    return json.loads(urllib.request.urlopen(req,timeout=15).read().decode('utf-8','ignore'))
for code in sys.argv[1:]:
    try:
        r=post('http://www.cninfo.com.cn/new/information/topSearch/detailOfQuery',{'keyWord':code,'maxNum':'10'})
        t=r.get('keyBoardList') or []
        if not t: print(code,'no-org'); continue
        org=t[0]['orgId']; name=t[0].get('category') or t[0].get('zwjc')
        q=post('http://www.cninfo.com.cn/new/hisAnnouncement/query',{'pageNum':'1','pageSize':'30','column':'szse','tabName':'fulltext','plate':'','stock':code+','+org,'searchkey':'','secDate':'2026-12-06~2026-12-06','category':'','trade':'','seDate':'','sortName':'','sortType':'','isHLtitle':'true'})
        anns=q.get('announcements') or []
        print('--',code,name,'count',len(anns))
        for a in anns[:6]:
            print('   ',a.get('announcementTitle'),'| http://static.cninfo.com.cn/'+a.get('adjunctUrl',''))
    except Exception as e:
        print(code,'ERR',e)
