# -*- coding: utf-8 -*-
"""按公司名查巨潮公告，取 PDF 直链（12-05 早报补录用）"""
import json, sys, urllib.request

H = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0",
    "Referer": "http://www.cninfo.com.cn/new/commonUrl?url=disclosure/list/notice",
    "X-Requested-With": "XMLHttpRequest",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Accept": "application/json, text/javascript, */*; q=0.01",
}
URL = "http://www.cninfo.com.cn/new/hisAnnouncement/query"


def post(key, se="2026-12-04~2026-12-05"):
    body = {
        "pageNum": 1, "pageSize": 30, "column": "szse", "tabName": "fulltext",
        "plate": "", "stock": "", "searchkey": key, "secid": "", "category": "",
        "trade": "", "seDate": se, "sortName": "", "sortType": "", "isHLtitle": "true",
    }
    data = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in body.items()).encode()
    req = urllib.request.Request(URL, data=data, headers=H)
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))


for key in sys.argv[1:]:
    try:
        d = post(key)
        anns = d.get("announcements") or []
        print(f"\n=== {key}  total={d.get('totalRecordNum')} ===")
        for a in anns[:8]:
            print(f"  {a['announcementTitle']}")
            print(f"    http://static.cninfo.com.cn/{a['adjunctUrl']}")
    except Exception as e:
        print(key, "ERR", e)