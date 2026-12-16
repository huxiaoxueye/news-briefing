# -*- coding: utf-8 -*-
"""逐源实测响应速度。

分两类：
  A. 接口类（emfeed / cnfeed 实际调用的端点）——直接测接口耗时
  B. 域名类（稿件里高频引用的站点）——测首字节耗时 TTFB 与总耗时

每源测 3 次取中位数，避免单次抖动误判。
"""
import time, json, ssl, socket, urllib.request, urllib.parse, statistics, sys

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

N = 3


def probe(url, referer=None, data=None, timeout=20):
    """返回 (中位耗时秒, 字节数, 状态)"""
    hdr = {"User-Agent": UA,
           "Accept": "text/html,application/json,text/plain,*/*"}
    if referer:
        hdr["Referer"] = referer
    ts, sizes, err = [], [], None
    for i in range(N):
        try:
            req = urllib.request.Request(url, data=data, headers=hdr)
            t0 = time.perf_counter()
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
                body = r.read()
            ts.append(time.perf_counter() - t0)
            sizes.append(len(body))
        except Exception as e:
            err = "%s: %s" % (type(e).__name__, str(e)[:60])
            ts.append(None)
        time.sleep(0.15)
    ok = [t for t in ts if t is not None]
    if not ok:
        return None, 0, err
    return statistics.median(ok), (sizes[0] if sizes else 0), (err if len(ok) < N else None)


# ---------------- A. 接口类 ----------------
API = [
    ("东财·早餐列表(1207)", "https://np-listapi.eastmoney.com/comm/web/getNewsByColumns"
     "?client=web&biz=web_news_col&column=1207&order=1&needInteractData=0&page_index=1&page_size=12"
     "&req_trace=1&fields=code,showTime,title,mediaName,summary,url,image",
     "https://stock.eastmoney.com/", None),
    ("东财·晚间列表(1205)", "https://np-listapi.eastmoney.com/comm/web/getNewsByColumns"
     "?client=web&biz=web_news_col&column=1205&order=1&needInteractData=0&page_index=1&page_size=12"
     "&req_trace=1&fields=code,showTime,title,mediaName,summary,url,image",
     "https://stock.eastmoney.com/", None),
    ("东财·公告速递(398)", "https://np-listapi.eastmoney.com/comm/web/getNewsByColumns"
     "?client=web&biz=web_news_col&column=398&order=1&needInteractData=0&page_index=1&page_size=12"
     "&req_trace=1&fields=code,showTime,title,mediaName,summary,url,image",
     "https://stock.eastmoney.com/", None),
    ("东财·联播集锦(1818)", "https://np-listapi.eastmoney.com/comm/web/getNewsByColumns"
     "?client=web&biz=web_news_col&column=1818&order=1&needInteractData=0&page_index=1&page_size=12"
     "&req_trace=1&fields=code,showTime,title,mediaName,summary,url,image",
     "https://stock.eastmoney.com/", None),
    ("东财·利好一览(1819)", "https://np-listapi.eastmoney.com/comm/web/getNewsByColumns"
     "?client=web&biz=web_news_col&column=1819&order=1&needInteractData=0&page_index=1&page_size=12"
     "&req_trace=1&fields=code,showTime,title,mediaName,summary,url,image",
     "https://stock.eastmoney.com/", None),
    ("东财·7x24快讯", "https://np-weblist.eastmoney.com/comm/web/getFastNewsList"
     "?client=web&biz=web_news_col&fastColumn=102&sortEnd=&pageSize=50&req_trace=1",
     "https://kuaixun.eastmoney.com/", None),
    ("巨潮·公告查询", "http://www.cninfo.com.cn/new/hisAnnouncement/query",
     "http://www.cninfo.com.cn/",
     b"pageNum=1&pageSize=30&column=szse&tabName=fulltext&sortName=&sortType="
     b"&isHLtitle=true&seDate=2026-12-04~2026-12-05&searchkey=%E5%9B%9E%E8%B4%AD"),
]

# ---------------- B. 域名类（稿件高频） ----------------
DOMAINS = [
    ("腾讯新闻", "https://news.qq.com/"),
    ("东方财富", "https://finance.eastmoney.com/"),
    ("新浪财经", "https://finance.sina.com.cn/"),
    ("财联社", "https://www.cls.cn/"),
    ("证券时报", "https://www.stcn.com/"),
    ("上海证券报", "https://www.cnstock.com/"),
    ("网易财经", "https://www.163.com/"),
    ("新华财经", "https://www.cnfin.com/"),
    ("中国基金报", "https://www.chnfund.com/"),
    ("央广网", "https://www.cnr.cn/"),
    ("中新经纬", "https://www.jwview.com/"),
    ("新华网", "https://www.news.cn/"),
    ("中国政府网", "https://www.gov.cn/"),
    ("中国经济网", "https://www.ce.cn/"),
    ("央视新闻", "https://ysxw.cctv.cn/"),
    ("同花顺", "https://www.10jqka.com.cn/"),
    ("央视网", "https://news.cctv.com/"),
    ("中国新闻网", "https://www.chinanews.com.cn/"),
    ("每日经济新闻", "https://www.nbd.com.cn/"),
    ("澎湃新闻", "https://www.thepaper.cn/"),
    ("巨潮资讯", "https://www.cninfo.com.cn/"),
    ("证券日报", "https://www.zqrb.cn/"),
    ("凤凰网财经", "https://finance.ifeng.com/"),
    ("金十数据", "https://xnews.jin10.com/"),
    ("中国青年网", "https://news.youth.cn/"),
    ("21世纪经济报道", "https://www.21jingji.com/"),
    ("人民日报", "https://paper.people.com.cn/"),
    ("华尔街见闻", "https://wallstreetcn.com/"),
    ("外交部", "https://www.mfa.gov.cn/"),
    ("中国证券报", "https://www.cs.com.cn/"),
    ("金融界", "https://www.jrj.com.cn/"),
    ("汇通网", "https://www.fx678.com/"),
    ("科技日报", "https://www.stdaily.com/"),
    ("南方+", "https://www.nfnews.com/"),
    ("云南网", "https://news.yunnan.cn/"),
    ("上海有色网", "https://news.smm.cn/"),
    ("36氪", "https://36kr.com/"),
    ("IT之家", "https://www.ithome.com/"),
    ("人民网", "https://www.people.com.cn/"),
    ("微信公众号", "https://mp.weixin.qq.com/"),
    ("证监会", "https://www.csrc.gov.cn/"),
    ("央行", "http://www.pbc.gov.cn/"),
    ("统计局", "https://www.stats.gov.cn/"),
    ("发改委", "https://www.ndrc.gov.cn/"),
    ("财政部", "https://www.mof.gov.cn/"),
    ("工信部", "https://www.miit.gov.cn/"),
    ("商务部", "https://www.mofcom.gov.cn/"),
    ("上交所", "https://www.sse.com.cn/"),
    ("深交所", "https://www.szse.cn/"),
    ("北交所", "https://www.bse.cn/"),
    ("外汇交易中心", "https://www.chinamoney.com.cn/"),
    ("国家外汇局", "https://www.safe.gov.cn/"),
    ("金融监管总局", "https://www.nfra.gov.cn/"),
    ("海关总署", "http://www.customs.gov.cn/"),
    ("能源局", "https://www.nea.gov.cn/"),
    ("路透", "https://www.reuters.com/"),
    ("彭博", "https://www.bloomberg.com/"),
    ("美联储", "https://www.federalreserve.gov/"),
]

print("=" * 78)
print("A. 接口类（采集工具实际调用端点）　每源 %d 次取中位数" % N)
print("=" * 78)
print("%-24s %10s %10s  %s" % ("源", "中位耗时", "响应字节", "备注"))
api_res = []
for name, url, ref, data in API:
    t, size, err = probe(url, ref, data)
    api_res.append((name, t, size, err))
    if t is None:
        print("%-24s %10s %10s  ✗ %s" % (name, "失败", "-", err))
    else:
        print("%-24s %9.2fs %10d  %s" % (name, t, size, ("⚠ " + err) if err else ""))

print()
print("=" * 78)
print("B. 域名类（稿件高频引用站点首页）")
print("=" * 78)
print("%-18s %10s %10s  %s" % ("源", "中位耗时", "响应字节", "备注"))
dom_res = []
for name, url in DOMAINS:
    t, size, err = probe(url)
    dom_res.append((name, url, t, size, err))
    if t is None:
        print("%-18s %10s %10s  ✗ %s" % (name, "失败", "-", err))
    else:
        print("%-18s %9.2fs %10d  %s" % (name, t, size, ("⚠ " + err) if err else ""))

# 汇总分档
print()
print("=" * 78)
print("分档汇总")
print("=" * 78)
ok = [(n, t) for n, u, t, s, e in dom_res if t is not None]
fail = [(n, e) for n, u, t, s, e in dom_res if t is None]
fast = [n for n, t in ok if t < 1.0]
mid = [n for n, t in ok if 1.0 <= t < 3.0]
slow = [n for n, t in ok if t >= 3.0]
print("快（<1.0s）%d 个：%s" % (len(fast), "、".join(fast)))
print("中（1.0—3.0s）%d 个：%s" % (len(mid), "、".join(mid)))
print("慢（≥3.0s）%d 个：%s" % (len(slow), "、".join(slow)))
print("不可达 %d 个：%s" % (len(fail), "、".join("%s(%s)" % (n, e) for n, e in fail)))

with open("07_临时/speed.json", "w", encoding="utf-8") as f:
    json.dump({"api": api_res, "domain": dom_res}, f, ensure_ascii=False, indent=1)
print("\n原始数据已存 07_临时/speed.json")
