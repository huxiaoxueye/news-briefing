import sys, json, time, urllib.parse, urllib.request

API = "http://www.cninfo.com.cn/new/hisAnnouncement/query"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
REF = "http://www.cninfo.com.cn/new/commonUrl?url=disclosure/list/notice"


def post(extra):
    body = {"pageNum": 1, "pageSize": 50, "column": "szse",
            "tabName": "fulltext", "sortName": "", "sortType": "",
            "isHLtitle": "true"}
    body.update(extra)
    data = urllib.parse.urlencode(body).encode()
    req = urllib.request.Request(API, data=data, headers={
        "User-Agent": UA, "Referer": REF,
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


d = post({"seDate": "2026-12-04~2026-12-05", "searchkey": "购买资产"})
print("total", d.get("totalRecordNum"))
for a in (d.get("announcements") or [])[:50]:
    t = a.get("announcementTitle", "")
    if "华锐" in t or "明和" in t:
        print(t, "http://static.cninfo.com.cn/" + a["adjunctUrl"])