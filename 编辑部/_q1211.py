import sys, json
sys.path.insert(0,'.')
import cnfeed as C

def q(key, n=8):
    d = C._post({"seDate":"2026-12-10~2026-12-11","searchkey":key,"pageNum":1})
    anns = (d or {}).get("announcements") or []
    print("=== %s  total=%s" % (key, (d or {}).get("totalRecordNum")))
    for a in anns[:n]:
        t = C.clean(a.get("announcementTitle",""))
        print("  ", a.get("secCode"), a.get("secName"), a.get("announcementTime") and C._fmt(a.get("announcementTime")) if hasattr(C,'_fmt') else a.get("announcementTime"), t[:60])
        print("     ", C.PDF_BASE + a.get("adjunctUrl",""))

for k in sys.argv[1:]:
    q(k)
