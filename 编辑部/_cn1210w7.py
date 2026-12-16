import json, urllib.request, urllib.parse, time
def q(key):
    url = "http://www.cninfo.com.cn/new/fulltextSearch/full?" + urllib.parse.urlencode({
        "searchkey": key, "sdate": "", "edate": "", "isfulltext": "false",
        "sortName": "pubdate", "sortType": "desc", "pageNum": 1, "pageSize": 10,
        "_": int(time.time()*1000)})
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Referer": "http://www.cninfo.com.cn/new/commonUrl?url=disclosure/list/notice",
        "Accept": "application/json, text/javascript, */*; q=0.01"})
    d = json.loads(urllib.request.urlopen(req, timeout=25).read().decode("utf-8","ignore"))
    for it in (d.get("announcements") or []):
        print(it.get("secCode"), it.get("secName"), "|", str(it.get("announcementTitle")).replace("<em>","").replace("</em>",""), "|", it.get("adjunctUrl"), "|", it.get("announcementTime"))
for k in ["000838","金科股份","000656"]:
    print("=== searchkey:", k)
    try: q(k)
    except Exception as e: print("ERR", e)
