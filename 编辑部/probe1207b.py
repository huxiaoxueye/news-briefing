# -*- coding: utf-8 -*-
import json, urllib.request, urllib.parse

def post(url, data):
    req = urllib.request.Request(
        url, data=urllib.parse.urlencode(data).encode(),
        headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/x-www-form-urlencoded",
                 "Referer": "https://www.cninfo.com.cn/new/commonUrl?url=disclosure/list/notice"})
    return json.loads(urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore"))

targets = {"东阳光": "600673", "华懋科技": "603306", "华光环能": "600475"}
for name, code in targets.items():
    for d in ["2026-12-08", "2026-12-07"]:
        try:
            r = post("https://www.cninfo.com.cn/new/fulltextSearch/full",
                     {"searchkey": name, "sdate": d, "edate": d, "isfulltext": "false",
                      "sortName": "pubdate", "sortType": "desc", "pageNum": "1", "pageSize": "30"})
        except Exception as e:
            print(name, d, "ERR", e); continue
        anns = r.get("announcements") or []
        print(name, d, "->", len(anns))
        for a in anns[:8]:
            print("    ", a.get("announcementTitle"), "|", a.get("adjunctUrl"))
        if anns:
            break