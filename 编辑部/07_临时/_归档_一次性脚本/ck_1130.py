import urllib.request, ssl, concurrent.futures

urls = [
    "https://m.cnfin.com/yw-lb//zixun/20261130/4502166_1.html",
    "https://news.qq.com/rain/a/20261130A0BC3200",
    "https://www.chnfund.com/article/AR4ec30bc4-ce90-dd7e-c074-3a253dcdc525",
    "https://news.qq.com/rain/a/20261130A0DSH800",
    "https://www.news.cn/politics/20261130/0ae593146ac34a21b38d2186ce7fcf72/c.html",
    "https://news.qq.com/rain/a/20261130A01MC900",
    "https://news.qq.com/rain/a/20261130A0E30O00",
    "https://www.cls.cn/detail/2548116",
    "https://news.qq.com/rain/a/20261130A0E7C300",
    "https://news.qq.com/rain/a/20261130A0ALIU00",
    "https://xnews.jin10.com/details/236417",
    "https://finance.people.com.cn/n1/2026/1130/c1004-40843094.html",
    "https://m.jrj.com.cn/madapter/finance/2026/11/30152859321697.shtml",
    "https://qhweb.eastmoney.com/news/202611303942629915.html",
    "https://finance.sina.com.cn/jjxw/2026-11-30/doc-inkapcie7972130.shtml",
    "https://news.qq.com/rain/a/20261130A083RK00",
    "https://trb.mofcom.gov.cn/myjjdc/art/2026/art_830c3917499a4c338ae335cc87784f2f.html",
    "https://m.10jqka.com.cn/20261130/c682344116.shtml",
    "https://finance.eastmoney.com/a/202611303943016031.html",
    "https://www.cls.cn/detail/2548615",
    "https://news.qq.com/rain/a/20261130A0EQEX00",
    "https://www.cls.cn/detail/2548555",
    "https://news.qq.com/rain/a/20261130A0F1SP00",
    "https://www.chnfund.com/article/6c7bcd83-5fb0-e51f-0bae-3a253e58041b",
    "https://www.cnfin.com/gs-lb/detail/20261130/4502323_1.html",
    "https://finance.sina.cn/2026-11-30/detail-inkapira3438574.d.html",
    "https://m.jrj.com.cn/madapter/finance/2026/11/30171659323212.shtml",
    "https://news.qq.com/rain/a/20261130A0F2G800",
    "https://www.cnfin.com/hg-lb/detail/20261130/4502294_1.html",
    "https://www.prnasia.com/story/558555-1.shtml",
    "https://news.qq.com/rain/a/20261130A0BSQ100",
    "https://news.qq.com/rain/a/20261130A0DV8T00",
    "https://www.stcn.com/article/detail/4360125.html",
    "https://www.stcn.com/article/detail/4360071.html",
    "https://www.yicai.com/brief/",
    "https://news.qq.com/rain/a/20261130A0F24X00",
    "https://news.qq.com/rain/a/20261130A0EBTH00",
    "https://news.qq.com/rain/a/20261130A0C0X400",
    "https://www.chnfund.com/article/e8c87362-c94a-49e0-aac2-3a253d6e5dfb",
    "https://news.qq.com/rain/a/20261130A0ALQ000",
    "https://www.cnr.cn/newscenter/native/gd/kx/20261130/t20261130_527887708.shtml",
    "https://news.qq.com/rain/a/20261130A0EFMU00",
]

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


def chk(u):
    err = ""
    for scheme in (u, u.replace("https://", "http://", 1)):
        try:
            req = urllib.request.Request(scheme, headers={"User-Agent": UA, "Accept": "*/*"})
            r = urllib.request.urlopen(req, timeout=25, context=ctx)
            body = r.read(2000)
            return (u, r.status, len(body))
        except Exception as e:
            err = str(e)[:60]
    return (u, "ERR", err)


with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
    for r in ex.map(chk, urls):
        print(r[1], r[2], r[0])