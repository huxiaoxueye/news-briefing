# -*- coding: utf-8 -*-
"""第三轮：把归档实际使用的域名映射到信源库层级，找出定位缺失与错配。"""
import os, re, glob, collections, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.path.join(ROOT, "05_归档")
LINK_RE = re.compile(r"\[([^\]\|]{1,40})\]\((https?://[^\)\s]+)\)")

# ---- 信源库登记的域名 → 层级（按《信源库与合规红线》v1.4 逐条录入）----
LIB = {
    # S 官方原文
    "pbc.gov.cn": ("S", "央行"), "safe.gov.cn": ("S", "外汇局"),
    "chinamoney.com.cn": ("S", "外汇交易中心"), "csrc.gov.cn": ("S", "证监会"),
    "nfra.gov.cn": ("S", "金融监管总局"), "sse.com.cn": ("S", "上交所"),
    "szse.cn": ("S", "深交所"), "bse.cn": ("S", "北交所"),
    "chinaclear.cn": ("S", "中国结算"), "cninfo.com.cn": ("S", "巨潮资讯"),
    "static.cninfo.com.cn": ("S", "巨潮资讯PDF"),
    "stats.gov.cn": ("S", "统计局"), "ndrc.gov.cn": ("S", "发改委"),
    "mof.gov.cn": ("S", "财政部"), "miit.gov.cn": ("S", "工信部"),
    "mofcom.gov.cn": ("S", "商务部"), "customs.gov.cn": ("S", "海关总署"),
    "nea.gov.cn": ("S", "能源局"), "mohurd.gov.cn": ("S", "住建部"),
    "mnr.gov.cn": ("S", "自然资源部"), "mee.gov.cn": ("S", "生态环境部"),
    "nda.gov.cn": ("S", "国家数据局"), "gov.cn": ("S", "中国政府网"),
    "mfa.gov.cn": ("S", "外交部"),
    "federalreserve.gov": ("S", "美联储"), "bls.gov": ("S", "美国劳工统计局"),
    "commerce.gov": ("S", "美国商务部"), "ecb.europa.eu": ("S", "欧洲央行"),
    "boj.or.jp": ("S", "日本央行"), "bok.or.kr": ("S", "韩国银行"),
    "imf.org": ("S", "IMF"), "worldbank.org": ("S", "世界银行"),
    "opec.org": ("S", "OPEC"), "iea.org": ("S", "IEA"), "wto.org": ("S", "WTO"),
    # A 通讯社
    "xinhuanet.com": ("A", "新华社"), "news.cn": ("A", "新华网/新华社"),
    "chinanews.com.cn": ("A", "中新社"), "chinanews.com": ("A", "中新网"),
    "jwview.com": ("A", "中新经纬"), "news.youth.cn": ("A", "中国青年网"),
    "people.com.cn": ("A", "人民网"), "paper.people.com.cn": ("A", "人民日报"),
    "reuters.com": ("A", "路透"), "bloomberg.com": ("A", "彭博"),
    "apnews.com": ("A", "美联社"),
    # B 主流财经
    "cls.cn": ("B", "财联社"), "stcn.com": ("B", "证券时报"),
    "yicai.com": ("B", "第一财经"), "21jingji.com": ("B", "21世纪经济报道"),
    "nbd.com.cn": ("B", "每日经济新闻"), "163.com": ("B", "网易财经"),
    "caixin.com": ("B", "财新"), "chnfund.com": ("B", "中国基金报"),
    "cnstock.com": ("B", "上海证券报"), "paper.cnstock.com": ("B", "上海证券报"),
    "cs.com.cn": ("B", "中国证券报"), "epaper.cs.com.cn": ("B", "中国证券报"),
    "jnzstatic.cs.com.cn": ("B", "中证网"), "eeo.com.cn": ("B", "经济观察报"),
    "sfccn.com": ("B", "南方财经"), "jiemian.com": ("B", "界面新闻"),
    "thepaper.cn": ("B", "澎湃新闻"), "m.thepaper.cn": ("B", "澎湃新闻"),
    "ysxw.cctv.cn": ("B", "央视新闻"), "news.cctv.com": ("B", "央视网"),
    "xnews.jin10.com": ("B", "金十数据"), "finance.ifeng.com": ("B", "凤凰网财经"),
    "jrj.com.cn": ("B", "金融界"), "stock.jrj.com.cn": ("B", "金融界"),
    "fx678.com": ("B", "汇通网"), "nfnews.com": ("B", "南方+"),
    "news.yunnan.cn": ("B", "云南网"), "stdaily.com": ("B", "科技日报"),
    "zqrb.cn": ("B", "证券日报"), "gficn.com": ("B", "国际金融报"),
    "caijing.com.cn": ("B", "财经杂志"), "huanqiu.com": ("B", "环球时报"),
    "cankaoxiaoxi.com": ("B", "参考消息"), "10jqka.com.cn": ("B", "同花顺"),
    "m.10jqka.com.cn": ("B", "同花顺"), "stock.10jqka.com.cn": ("B", "同花顺"),
    "eastmoney.com": ("B", "东方财富"), "finance.eastmoney.com": ("B", "东方财富"),
    "finance.sina.com.cn": ("B", "新浪财经"), "finance.sina.cn": ("B", "新浪财经"),
    "wallstreetcn.com": ("B", "华尔街见闻"),
    # C 行业垂媒
    "ithome.com": ("C", "IT之家"), "news.smm.cn": ("C", "上海有色网"),
    "36kr.com": ("C", "36氪"), "techcrunch.com": ("C", "TechCrunch"),
    "theinformation.com": ("C", "The Information"),
    "cnbc.com": ("C", "CNBC"), "seekingalpha.com": ("C", "Seeking Alpha"),
    "marketwatch.com": ("C", "MarketWatch"), "nikkei.com": ("C", "日经"),
    "yna.co.kr": ("C", "韩联社"), "barrons.com": ("C", "Barron's"),
    # D 不可作事实来源
    "caifuhao.eastmoney.com": ("D", "东财财富号"),
    "mp.weixin.qq.com": ("D", "微信公众号"),
    "xueqiu.com": ("D", "雪球"), "guba.eastmoney.com": ("D", "股吧"),
    "zhihu.com": ("D", "知乎"), "tieba.baidu.com": ("D", "贴吧"),
    "reddit.com": ("D", "Reddit"),
    # 转载平台（6.2 定性，非原发媒体）
    "news.qq.com": ("P", "腾讯新闻(转载平台)"),
}

by_dom = collections.Counter()
dom_label = collections.defaultdict(collections.Counter)
total = 0
for sub in ("2026-11", "2026-12"):
    d = os.path.join(ARCH, sub)
    if not os.path.isdir(d):
        continue
    for f in sorted(glob.glob(os.path.join(d, "*.md"))):
        txt = open(f, encoding="utf-8").read()
        for label, url in LINK_RE.findall(txt):
            total += 1
            host = urllib.parse.urlparse(url).netloc.lower()
            if host.startswith("www."):
                host = host[4:]
            by_dom[host] += 1
            dom_label[host][label] += 1


def lookup(host):
    """域名后缀匹配"""
    if host in LIB:
        return LIB[host]
    parts = host.split(".")
    for i in range(len(parts) - 1):
        suf = ".".join(parts[i:])
        if suf in LIB:
            return LIB[suf]
    return (None, None)


lvl_cnt = collections.Counter()
lvl_dom = collections.defaultdict(set)
unreg = []
for host, n in by_dom.items():
    lv, nm = lookup(host)
    if lv is None:
        unreg.append((host, n))
    else:
        lvl_cnt[lv] += n
        lvl_dom[lv].add(host)

print("=" * 88)
print("层级实际分布（%d 条链接 / %d 个域名）" % (total, len(by_dom)))
print("=" * 88)
NAMES = {"S": "S 官方原文", "A": "A 通讯社", "B": "B 主流财经",
         "C": "C 行业垂媒", "D": "D 自媒体/平台", "P": "P 转载平台"}
for lv in ("S", "A", "B", "C", "P", "D"):
    n = lvl_cnt[lv]
    print("%-14s %5d 条  %5.1f%%   %3d 个域名" % (NAMES[lv], n, n / total * 100, len(lvl_dom[lv])))
un = sum(n for _, n in unreg)
print("%-14s %5d 条  %5.1f%%   %3d 个域名" % ("未收录", un, un / total * 100, len(unreg)))

print()
print("=" * 88)
print("未收录域名 TOP 30（用得多但信源库没有定位）")
print("=" * 88)
unreg.sort(key=lambda x: -x[1])
for host, n in unreg[:30]:
    labs = "/".join("%s:%d" % kv for kv in dom_label[host].most_common(2))
    print("%-30s %4d 条  %4.1f%%   标注：%s" % (host, n, n / total * 100, labs))

print()
print("未收录合计 %d 条（%.1f%%），其中 ≥3 次的 %d 个域名：" % (
    un, un / total * 100, len([1 for h, n in unreg if n >= 3])))
print("、".join("%s(%d)" % (h, n) for h, n in unreg if n >= 3))

print()
print("=" * 88)
print("D 级与转载平台实际使用（合规风险）")
print("=" * 88)
for lv in ("D", "P"):
    for host in sorted(lvl_dom[lv], key=lambda h: -by_dom[h]):
        labs = "/".join("%s:%d" % kv for kv in dom_label[host].most_common(3))
        print("%-3s %-28s %4d 条   %s" % (lv, host, by_dom[host], labs))

print()
print("=" * 88)
print("汇编/线索源被当作出处的情况（按标注名识别）")
print("=" * 88)
LINE_RE = re.compile(r"早餐|早报|盘前|速览|汇总|集锦|一览|速递|要闻|简报")
lab_all = collections.Counter()
for sub in ("2026-11", "2026-12"):
    d = os.path.join(ARCH, sub)
    if not os.path.isdir(d):
        continue
    for f in sorted(glob.glob(os.path.join(d, "*.md"))):
        for label, url in LINK_RE.findall(open(f, encoding="utf-8").read()):
            lab_all[label] += 1
hits = [(l, n) for l, n in lab_all.items() if LINE_RE.search(l)]
hits.sort(key=lambda x: -x[1])
tot_line = sum(n for _, n in hits)
for l, n in hits:
    print("%-30s %4d 条" % (l, n))
print("合计 %d 条（%.1f%%）标注名含汇编特征词" % (tot_line, tot_line / total * 100))
