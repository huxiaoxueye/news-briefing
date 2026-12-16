import sys, re
sys.path.insert(0,'.')
import cnfeed as C
from datetime import datetime
def clean(s): return re.sub(r"<[^>]+>","",s or "").replace("&nbsp;"," ").strip()
def anns(kw, pages=3, days=("2026-12-12","2026-12-11")):
    out=[]
    for p in range(1,pages+1):
        d = C._post({"searchkey":kw, "pageNum":p})
        a = d.get("announcements") or []
        if not a: break
        out.extend(a)
    res=[]; seen=set()
    for x in out:
        ts=x.get("announcementTime")
        try: dt = datetime.fromtimestamp(int(ts)/1000)
        except Exception: continue
        if dt.strftime("%Y-%m-%d") not in days: continue
        u = C.PDF_BASE+x.get("adjunctUrl","")
        if u in seen: continue
        seen.add(u)
        res.append((x.get("secCode"), clean(x.get("secName")), clean(x.get("announcementTitle")), dt.strftime("%Y-%m-%d"), u))
    return res
if __name__=="__main__":
    for kw in sys.argv[1:]:
        r=anns(kw)
        print("=== %s (%d)"%(kw,len(r)))
        for c,n,t,d,u in r:
            print("  [%s] %s %s %s"%(c,n,d,t[:70]))
            print("     ",u)
