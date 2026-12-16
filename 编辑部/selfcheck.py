# -*- coding: utf-8 -*-
"""
编辑部成稿自检脚本  selfcheck.py  v2.9
=====================================
把《签发门禁清单》中可机检的项目固化为一次执行。

v2.5 相对 v2.4 的新增（2026-11-29）：
  [新增] --ontime 指标表准时率与发布日志对账（措施 26）
         11-29 早报 08:17 才 finish，指标表却记 1/1「准点 --finish…迟 17 分」，
         自相矛盾且已计入累计；11-26 早报反向（日志 08:09 在硬线内却记 0/1）。
         四个错项方向相反 → 口径从未统一。判定收敛为 _judge_ontime()：
         晚 ≤10 分准时、早发 <-10 分不并入、跨日不判不臆造。
         边界样本 18 组全通过（含 3 组正向），22 期回归 A 级仍 0。

v2.4 相对 v2.3 的新增（2026-11-25）：
  [新增] 8m 跨刊整段搬运（B 级）
         《章程》2.1 允许后刊对重叠期重大新闻**重复采编**，但禁止"一字不改地搬运"。
         判据：与同日／前一日其他刊的条目做首句指纹比对，若某条目的
         正文前 40 字（去标点）与他刊条目**完全相同**，判为搬运。
         注意与 8l 的区别：8l 查**同一篇内**重复粘贴（事故），
         8m 查**跨刊**大幅雷同（重复采编执行走样）。二者不重叠。
         只报 B 级提示不阻断——重复采编本身是允许的，是否构成搬运须人判断。
  [修正] 速览字数门限与《内容规范》5.1.1 对齐：80→70、35→40。
         旧版按 >80／<35 判定，71—80 与 35—39 两区间成盲区
         （7 期实测 2 条落盲区未被报出）。已过 6 条边界样本验证。

v2.3 相对 v2.2 的新增（2026-11-23）：
  [新增] 8j 社会新闻类个案（B 级 / C 级）——《章程》2.2.1 题材边界
         （源自总编辑「这类社会新闻以后都不采编」指示）
         硬判据落在**量刑动词**（宣判／被判／获刑／死缓／双开），不落在罪名名词。
         理由：政策稿会合法出现「受贿罪量刑标准」「事故隐患排查」，按名词匹配大量误报；
         按动作匹配才对应「主角是个人」这一实质。国际新闻节整节豁免——地缘冲突
         必然伴随伤亡通报，一并报会每期制造噪音，反使规则失效。
         已做 9 组双向对照：5 条个案全命中、4 条政策类零误报。
  [新增] 8k 单条篇幅（B 级）——《内容规范》1.6
         正文 200 字／特别关注 250 字硬上限。存量稿（≤2026-11-23）降 C 级提示
         不阻断，当期稿须 --strict 全额执行。
         （源自总编辑「每条新闻太冗长，需要简明扼要」指示）
  [新增] 8l 同标题重复条目（B 级）
         源自批量替换后重复粘贴的实战事故；按"首句前 20 字指纹"判重。
  [新增] --strict 开关：跳过存量豁免，全额执行新标准（终检当期稿必用）

v2.2 相对 v2.1 的新增（2026-11-23，源自「对标新华社·人民日报」体检）：
  [新增] 政策生效日缺年份（B 级）——《内容规范》2.4.1
  [新增] 分项在前、合计在后（C 级）——《好稿标准》4.1 数字层次
  [新增] 政策类条目缺信源交代（C 级）——《好稿标准》3.1
  [新增] 观察段落缺时点落点／含空泛收尾（C 级）——《好稿标准》5.1
  说明：四项均已做双向验证（正向零误报＋负向可命中）。8i 的落点判据
        同时接受硬时点（今日/本周/M月D日）与相对时点（下一轮/公布时/评议后），
        因后者同样能让读者判断何时验证，不应判为缺失。

v2.0 相对 v1 的新增（2026-11-23，源自当天午报实战踩坑）：
  [新增] 链接内容验活：抓 <title>，识别「HTTP 200 但实为 404 页」的假活链（A 级）
  [新增] 标题日期与星期自洽核算（A 级）
  [新增] 标题农历核算（有 lunardate 时按实历校验，不符报 B 级）
  [新增] 正文「M月D日（周X）」星期自洽（A 级）
  [新增] 关键指标数字全文一致性（沪指／深成指／创业板指／中间价／两市成交）（B 级）
  [新增] 来源名—域名对照（C 级）
  [新增] 同一链接复用次数提示（C 级）

v1 原有：十节结构、标题四项、速览硬指标、编制说明残留、文末链接数一致性、
        禁用词、空链接、空节、传闻警示、窗口终点、逐条 GET 验活。

用法：
    python selfcheck.py <成稿路径> [更多路径...]
    python selfcheck.py --all              # 核对 05_归档 下全部成稿
    python selfcheck.py --all --links      # 附带逐条验活＋内容验活（慢，签发前必跑）
    python selfcheck.py <路径> --links --limit=10   # 只验前 10 条，快速自测
    python selfcheck.py <路径> --links --no-title   # 只验状态码，跳过内容核验（快）

退出码：0 全部通过；1 有 A 级问题；2 参数错误
"""
import re
import sys
import os
import glob
import datetime
import difflib

BASE = os.path.dirname(os.path.abspath(__file__))

VERSION = "v2.9"

# 【口径单一来源 v2.8】2026-12-04 措施 36。
# 字数口径曾在本文件内抄了两遍（速览一处、8k 一处），且两处正则不同；
# 07_临时 里 198 个一次性脚本又各抄一遍。抄错一个字符就被机检打回、
# 重跑一轮 stage——四轮返工的总根源。现统一从 textmetric 导入。
try:
    from textmetric import plain_len
except ImportError:
    sys.path.insert(0, BASE)
    from textmetric import plain_len

# --strict：跳过"存量稿豁免"，全额执行新标准（终检当期稿必用）
STRICT = False

# 6e 用的「链接 → 实际标题」缓存。由 --links 验活阶段回填，
# 单独跑（不带 --links）时为空 dict，6e 自动跳过——宁可漏报也不另发网络请求。
_agg_titles = {}

# ---------- 措施 42（2026-12-04）：东方财富汇编栏目判据 ----------
# 提在模块级，**不是**为了好看——tests/test_emfeed42.py 必须直接引用这两个
# 常量来验证。若把正则内联在 check() 里，测试就只能自己再抄一份，
# 抄一份就会漂移，漂移了测试还全绿，正是 draftcheck 口径分家三连的教训。
EM_HOST = re.compile(r"eastmoney\.com", re.I)
# 按「链接实际标题」判：东财五个每日汇编栏目
EM_AGG_TITLE = re.compile(
    r"(财经早餐|财经晚报|重大事项公告最新快递|公告最新快递|"
    r"新闻联播要闻集锦|晚间央视新闻联播|上市公司利好消息一览|利好消息一览)")
# 按「标注名」判：--links 未跑、无标题缓存时的兜底路
EM_AGG_NAME = re.compile(
    r"(财经早餐|财经晚报|公告速递|公告最新快递|新闻联播集锦|"
    r"联播集锦|利好消息一览|利好一览)")

# ---------- 措施 44（2026-12-04）：转载平台冒充原发媒体 ----------
# 同样提在模块级，供 tests/test_repost44.py 直接引用。
# 【判据设计】只拦"标注名是纯平台名"的写法：
#   · 「腾讯新闻」→ 拦（实测 67.5% 是转载，真实作者被抹掉）
#   · 「财联社·腾讯新闻」→ 放行（已标明原发媒体）
#   · 「新华社·腾讯新闻」→ 放行
# 平台白名单按"是否为转载平台"定，不按访问量——
# 新浪财经、网易号同理属转载平台，但 sina/163 的转载率未实测，
# 故**本次只纳入已实测的 qq.com**，其余待实测后再加（宁可漏报不可误杀）。
REPOST_HOST = re.compile(r"news\.qq\.com", re.I)
REPOST_BARE_NAME = re.compile(
    r"(腾讯新闻|腾讯|腾讯网|QQ新闻)")

# 「链接 → 页面真实作者」缓存。与 _agg_titles 一样由 --links 验活阶段回填，
# 不另发网络请求。腾讯自采账号名在此白名单内，命中即视为正规自采。
_page_authors = {}
TENCENT_OWN_ACCOUNTS = {"腾讯新闻", "新闻妹", "财经助手", "腾讯财经", "腾讯证券"}

# ---------- 6k 的判据常量（2026-12-04，措施 47） ----------
# 背景：制度写「公告以交易所原文为准」，三刊 Prompt 也这么写，
# 但 35 篇稿件里含公告关键词的条目 484 条，**巨潮 PDF 只引用 13 条**。
# 按主体收紧后实测：45 条 A 股公司公告类条目，**44 条（97.8%）只有媒体转述**。
# 例：长鑫科技 25—50 亿回购、紫金矿业 20—30 亿回购、海光信息首次回购 2.35 亿，
# 全部只引财联社——金额与股数经媒体转手，正是「数字逐字比对」最容易失真的地方。
#
# 判据分三路，缺一路都会误判（实测校准过程见下）：
#   ① 公告动作词（COMP_ANN）——命中才可能是公告；
#   ② 非 A 股主体排除（EXCL_ANN）——**必须有**，否则会把
#      「央行逆回购」「海外减持美债」「韩国放宽回购申报」「国库现金中标」
#      全部误判成上市公司公告（初版实测误报 7 条）；
#   ③ A 股主体识别（A_CODE / A_BOLD）——行内出现 6 位股票代码，
#      或「**公司名**：」这种简报写法。用公司名后缀白名单是**错的**
#      （初版漏掉紫金矿业、中航光电——矿业、光电不在后缀表里）。
COMP_ANN = re.compile(
    r"回购|增持|减持|重大资产重组|收购|定增|非公开发行|可转债"
    r"|业绩预告|中标|预中标|分红|停牌|退市|股权激励|控制权")
EXCL_ANN = re.compile(
    r"逆回购|MLF|降准|降息|LPR|公开市场操作|买断式|国库现金"
    r"|央行|人民银行|财政部|美债|美国|日本|韩国|欧洲|英国|印度|德国|法国"
    r"|海外投资者|全球|证监局|金融办|座谈会|交易所启动|SIDECAR|侧车")
A_CODE = re.compile(r"(?<!\d)(?:60\d{4}|00\d{4}|30\d{4}|68\d{4}|8[38]\d{4})(?!\d)")
A_BOLD = re.compile(r"\*\*([^*\n]{2,14})\*\*\s*[：:]")
# 法定披露原文域名：巨潮 + 沪深北交易所 + 港交所披露易
ANN_ORIGIN = re.compile(
    r"cninfo\.com\.cn|sse\.com\.cn|szse\.cn|hkexnews\.hk|bse\.cn", re.I)


# ---------- 6l 的判据常量（2026-12-05，措施 49） ----------
# 背景：全量梳理 38 篇 2499 条链接时发现一类新问题，比 6i/6j 更严重——
# **不是冒充媒体，而是替代了官方原文**：
#   「商务部公告」→ shanghaiinvest.com（商业转载站，页面自带 mofcom 官方 PDF 链）
#   「财新 PMI」  → iux24.com（内容农场，署名 Xurve View，改写自标普全球）
#   「DDR5 现货价」→ memoryindex.io（付费数据转售站，自述源为 TrendForce）
#   「OPEC+ 配额」 → rocketparrot.com（机构不明）
# 这四条全是 8.1 强制双源交叉的类别（宏观数据、重大政策、海外政治）。
# 6i/6j 处理「媒体名标错」——读者仍能看到内容；
# 6l 处理「把 S 级官方原文换成第三方页面」——读者看到的是二手转述。
#
# 【与 6i/6j 正交】6l 只管**官方机构**，机构词表**不含**新华社/人民日报/央视，
# 那是媒体，归 6i/6j 管辖。两者不重叠。
#
# 【为什么用结构判据而非逐字黑名单】diffcheck 主体提取已三次踩坑：
# 子串黑名单把「数据港」被"数据"误杀、单字黑名单被"港"误杀、
# 位置判断在「数据港」与「上交所向剑桥科技」上完全相反。
# 6l 用 **机构词 × 官方域名白名单** 的交叉，不用黑名单，故不重蹈覆辙。
OFFICIAL_ORG = re.compile(
    r"商务部|证监会|中国人民银行|央行|国家统计局|统计局"
    r"|国家发改委|国家发展改革委|发改委|财政部|工业和信息化部|工信部"
    r"|海关总署|国家能源局|能源局|外交部|国务院|中国政府网|国资委"
    r"|金融监管总局|国家外汇局|外汇局|自然资源部|生态环境部|住建部"
    r"|国家数据局|上交所|上海证券交易所|深交所|深圳证券交易所"
    r"|北交所|北京证券交易所|巨潮资讯|全国人大|国家网信办|网信办"
    r"|中国结算|外汇交易中心|中国外汇交易中心")

# 官方域名白名单：按**真后缀**匹配（支持子域名），不是子串。
# 实测必须支持子域名：11-30 晚报有「商务部贸易救济调查局」→trb.mofcom.gov.cn，
# 用精确匹配会误拦这个合规链接。
# gov.cn 覆盖全部中央与地方政府网（cq.gov.cn 等），均为官方。
OFFICIAL_DOMAINS = (
    "gov.cn", "pbc.gov.cn", "csrc.gov.cn", "mofcom.gov.cn", "stats.gov.cn",
    "ndrc.gov.cn", "mof.gov.cn", "miit.gov.cn", "customs.gov.cn",
    "nea.gov.cn", "mfa.gov.cn", "safe.gov.cn", "nfra.gov.cn",
    "mohurd.gov.cn", "mnr.gov.cn", "mee.gov.cn", "nda.gov.cn",
    "sasac.gov.cn", "npc.gov.cn", "cac.gov.cn",
    "sse.com.cn", "szse.cn", "bse.cn", "cninfo.com.cn",
    "chinamoney.com.cn", "chinaclear.cn", "hkexnews.hk",
)


def _host_of(url):
    """取 URL 的小写 host，去掉 www. 前缀。"""
    m = re.match(r"https?://([^/]+)", url or "", re.I)
    if not m:
        return ""
    h = m.group(1).lower().split("@")[-1].split(":")[0]
    return h[4:] if h.startswith("www.") else h


def is_official_domain(url):
    """域名是否为官方（真后缀匹配，支持子域名）。

    必须防相似域名骗过：gov.cn.evil.com / notgov.cn / fake-cninfo.com.cn
    都不能放行——所以用 host == d 或 host.endswith('.' + d) 判。
    """
    h = _host_of(url)
    if not h:
        return False
    for d in OFFICIAL_DOMAINS:
        if h == d or h.endswith("." + d):
            return True
    return False


def _label_segments(label):
    """标注名按「·／/|」切段。复合标注如「中国政府网·腾讯新闻」逐段判。"""
    return [s.strip() for s in re.split(r"[·／/|｜]", label or "") if s.strip()]


def claims_official(label):
    """标注名是否声称出自官方机构。"""
    return any(OFFICIAL_ORG.search(s) for s in _label_segments(label))


# ---------- 6m 的判据常量（2026-12-07，措施 54） ----------
# 正文章节条目中必须带「来源：」标注的最低比例。
# 45 期实测：42 期 = 1.00；最低两期 0.97（11-30 晚报）、0.98（12-07 晚报），
# 均为个别承接条目；12-07 早报 = 0.00（44 条零标注，最坏情况）。
# 取 0.90：与最接近的正常值 0.97 留 7 个百分点余量，与故障值 0.00
# 之间隔着一整段，不存在边界模糊。
SRC_RATIO_MIN = 0.90

# ---------- 6n 的判据常量（2026-12-08，措施 55） ----------
# 速览条目必须在正文找得到对应那条。判据＝四道门全不成立才算缺：
#   ① 速览条目里的链接在正文出现过（正常形态：同一条新闻两处引同一原文）
#   ② 条目里的「强标识符」（CR450／VVER-1200／3655.31 这类带小数或型号的数）
#      在正文里能找到
#   ③ 条目里的关键数额（≥100，按 万亿/亿/万 归一化后）在正文里能找到
#   ④ 条目与某一条正文的 4-gram 重合度 ≥ SKIM_COV_MIN
# 前四道任一道成立即放行，宁可漏报不误杀——这是 377 条全量回放的取舍。
SKIM_COV_MIN = 0.20

# ---------- 6d 跨刊黑名单（2026-12-05 加严，措施 49） ----------
# 背景：6d 原判据是「同一条汇编链接被 ≥3 个条目共用」，**按单篇计数**。
# 实测 26 条「陆家嘴财经早餐」是同一个 URL（news.qq.com/rain/a/20261128A04NEF00），
# 分布 11-28 早报 25 条、11-28 午报 1 条、11-30 早报 1 条——
# 11-28 早报会被拦住，但**跨刊单条复用（午报 1 条、11-30 早报 1 条）被放行**。
# 这是「词表靠穷举、阈值靠单篇计数」的固有局限。
#
# 改为：已判汇编源的 URL 记入黑名单，**任何刊再次引用即判 B**，不再看计数。
# 只加严不放宽，故不引入新的误报。
#
# 维护方式：把已确认的汇编源 URL 追加到 03_信源库/汇编源黑名单.txt（每行一个），
# 不必改代码。该文件不存在时只用下面的内置种子。
AGG_URL_BLACKLIST = {
    "news.qq.com/rain/a/20261128A04NEF00",   # 陆家嘴财经早餐，26 条共用
}


def _load_agg_blacklist():
    """读外部黑名单文件（可选），与内置种子合并。"""
    out = set(AGG_URL_BLACKLIST)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "03_信源库", "汇编源黑名单.txt")
    if os.path.isfile(p):
        try:
            with open(p, encoding="utf-8") as f:
                for ln in f:
                    ln = ln.strip()
                    if ln and not ln.startswith("#"):
                        out.add(_norm_agg_key(ln))
        except OSError:
            pass
    return out


def _norm_agg_key(url):
    """归一为 host+path（去协议、去查询串、去 www.、去尾斜杠），便于跨写法匹配。"""
    m = re.match(r"https?://([^/?#]+)([^?#]*)", (url or "").strip(), re.I)
    if not m:
        return (url or "").strip().lower()
    h = m.group(1).lower().split("@")[-1].split(":")[0]
    if h.startswith("www."):
        h = h[4:]
    return (h + m.group(2)).rstrip("/")


_AGG_BLACK = _load_agg_blacklist()


def is_agg_blacklisted(url):
    """该链接是否在汇编源黑名单内。"""
    return _norm_agg_key(url) in _AGG_BLACK



# ---------- 固定十节框架 ----------
SECTIONS = [
    "速览", "国内要闻", "宏观政策", "行业动态", "科技创新",
    "财经新闻", "公司新闻", "市场传闻", "国际新闻", "特别关注",
]
CN_NUM = "一二三四五六七八九十"

# 禁用词（宣传腔、模糊表述）
BANNED = ["据悉", "记者了解到", "有关人士表示", "业内人士指出",
          "值得注意的是", "不难看出", "众所周知", "重磅", "炸裂"]

WEEK_MAP = {0: "一", 1: "二", 2: "三", 3: "四", 4: "五", 5: "六", 6: "日"}

# ---------- 来源名—域名对照表 ----------
DOMAIN_MEDIA = {
    "stcn.com": ["证券时报"],
    "cnstock.com": ["中国证券网", "上海证券报", "上证报"],
    "cs.com.cn": ["中国证券报", "中证网"],
    "cls.cn": ["财联社"],
    "yicai.com": ["第一财经"],
    "21jingji.com": ["21世纪经济报道", "21财经", "21经济网"],
    "nbd.com.cn": ["每日经济新闻"],
    "chnfund.com": ["中国基金报"],
    "jwview.com": ["中新经纬"],
    "thepaper.cn": ["澎湃新闻"],
    "news.cn": ["新华网", "新华社"],
    "xinhuanet.com": ["新华网", "新华社"],
    "chinanews.com": ["中国新闻网", "中新社", "中新网"],
    "people.com.cn": ["人民网", "人民日报"],
    "youth.cn": ["中国青年网"],
    "ndrc.gov.cn": ["国家发展改革委", "国家发改委", "发改委"],
    "pbc.gov.cn": ["中国人民银行", "央行"],
    "mofcom.gov.cn": ["商务部"],
    "stats.gov.cn": ["国家统计局"],
    "csrc.gov.cn": ["证监会", "中国证监会"],
    "cnfin.com": ["新华财经", "中国金融信息网"],
    "eastmoney.com": ["东方财富"],
    "10jqka.com.cn": ["同花顺", "金十数据"],
    "fx678.com": ["汇通网"],
    "ithome.com": ["IT之家"],
    "gmw.cn": ["光明网", "光明日报"],
    "cctv.cn": ["央视新闻", "央视", "中央广播电视总台"],
    "cctv.com": ["央视新闻", "央视", "中央广播电视总台"],
    "szzg.gov.cn": ["数字中国建设峰会"],
    "cqcb.com": ["上游新闻"],
    "cq.gov.cn": ["重庆市人民政府网"],
    "jjckb.cn": ["经济参考网", "经济参考报"],
    "ce.cn": ["中国经济网", "经济日报"],
    "bbtnews.com.cn": ["北京商报"],
    "hexun.com": ["和讯", "和讯科技"],
    "sina.cn": ["新浪财经", "新浪"],
    "sina.com.cn": ["新浪财经", "新浪"],
    "163.com": ["网易", "网易号"],
    # 【2026-12-04 措施 44 修正】qq.com 是**转载平台**，不是原发媒体。
    # 实测 40 条抽样中 67.5% 为转载（真实作者为央视财经/华尔街见闻等）。
    # 原映射把平台名当正规媒体，会让 6d/6e 按媒体名放行转载链接。
    # 现保留映射（供"来源名—域名对照"用），但转载判定改由 6i/6j 按
    # **页面真实作者**负责——见 REPOST_HOST 与 6i/6j。
    "qq.com": ["腾讯新闻", "腾讯"],
    "wallstreetcn.com": ["华尔街见闻"],
    "yunnan.cn": ["云南网"],
    "mrjjxw.com": ["每日经济新闻"],
    "cnr.cn": ["央广网"],
    "chinatimes.net.cn": ["华夏时报", "华夏时报网"],
    "bjnews.com.cn": ["新京报"],
    "sctv.com": ["四川观察", "四川广播电视台"],
    "huanqiu.com": ["环球网", "环球时报"],
    "cninfo.com.cn": ["巨潮资讯"],
    "jrj.com.cn": ["金融界"],
    "un.org": ["联合国新闻", "联合国"],
    "chinamoney.com.cn": ["中国外汇交易中心"],
    "sse.com.cn": ["上交所", "上海证券交易所"],
    "szse.cn": ["深交所", "深圳证券交易所"],
    "bse.cn": ["北交所", "北京证券交易所"],
    "mof.gov.cn": ["财政部"],
    "miit.gov.cn": ["工信部", "工业和信息化部"],
    "customs.gov.cn": ["海关总署"],
    "chinanews.com.cn": ["中国新闻网", "中新社", "中新网"],
}

# 关键指标 → 正则（捕获数值）
NUM_ITEMS = {
    "上证指数": r"(?:上证综合指数|上证指数|上证综指|沪指)(?:报|收于|收报|报收)?\s*([\d,]+\.\d{1,2})\s*点",
    "深证成指": r"深证成指(?:报|收于|收报|报收)?\s*([\d,]+\.\d{1,2})\s*点",
    "创业板指": r"创业板指(?:报|收于|收报|报收)?\s*([\d,]+\.\d{1,2})\s*点",
    # 前置负向断言排除"前一交易日中间价为X"这类比较口径，否则会把前值误判为冲突
    "人民币中间价": r"(?<!前一交易日)(?<!上个交易日)(?<!上一交易日)(?<!昨日)中间价(?:报|为)?\s*(\d{1,2}\.\d{3,5})",
    "两市成交额": r"两市[^。，；]{0,14}?成交(?:额)?\s*([\d,\.]+)\s*亿",
}


def strip_code(text):
    """去掉围栏代码块，避免把模板示例当真内容。"""
    return re.sub(r"```.*?```", "", text, flags=re.S)


def _norm_num(s):
    return s.replace(",", "").rstrip(".")


# ---------- 农历辅助 ----------
_LMONTH = {1: "正", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六",
           7: "七", 8: "八", 9: "九", 10: "十", 11: "冬", 12: "腊"}
_LMONTH_ALT = {1: "一", 11: "十一", 12: "十二"}
_D1 = ["初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十"]
_D2 = ["十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九"]


def _day_spell(day):
    if day <= 10:
        return [_D1[day - 1]]
    if day <= 19:
        return [_D2[day - 11]]
    if day == 20:
        return ["二十", "二十"]
    if day <= 29:
        return ["廿" + _D1[day - 21][1], "二" + _D1[day - 21][1]]
    return ["三十"]


def calc_lunar(y, mo, d):
    """返回 (可读文本, 全部可接受写法集合)。无 lunardate 时返回 (None, None)。"""
    try:
        from lunardate import LunarDate
    except ImportError:
        return None, None
    try:
        ld = LunarDate.from_solar_date(y, mo, d)
    except Exception:
        return None, None
    month = ld.month
    day = ld.day
    leap = bool(getattr(ld, "isLeapMonth", getattr(ld, "leap", False)))
    ms = [_LMONTH[month]] + ([_LMONTH_ALT[month]] if month in _LMONTH_ALT else [])
    ds = _day_spell(day)
    forms = set()
    for m in ms:
        for dd in ds:
            forms.add(m + "月" + dd)
            if leap:
                forms.add("闰" + m + "月" + dd)
    text = ("闰" if leap else "") + _LMONTH[month] + "月" + ds[0]
    return text, forms


# ---------- 6f 的「资产族」词表（2026-12-01，措施 32，第三版） ----------
# 判据演进两版都被实跑否掉，记下来免得再走回头路：
#   v1 中文 bigram 文字重合 → 早报误杀 2 条：「《对外投资管理办法》今日施行」配
#      标题「明天起，一批新规开始施行」，语义完全对得上，字面几乎不重合。
#      **字面重合不等于话题相关。**
#   v2 板块归口（14 个并列板块，两集合不相交即报）→ 仍误杀 1 条：
#      「人民币中间价」与「货币市场日报」被当成两个板块——实际同一篇日报就含中间价。
#      **并列板块之间没有"近亲"关系，等于把同族当成异族。**
#   v3（本版）族（family）：先归板块，再把板块并成族，**族不相交才报**。
#      商品各品种同族、汇率与利率同族、美股与半导体同族——
#      这正是读者视角："点开商品行情看到芯片股"才是错，"点开货币市场日报
#      看到中间价"不是错。
ASSET_WORDS = {
    "美股": ["美股", "纳指", "道指", "标普500", "纳斯达克", "美股个股", "金龙指数"],
    "半导体": ["芯片", "存储", "DRAM", "晶圆", "光刻", "英伟达", "美光", "半导体", "GPU"],
    "A股": ["沪指", "上证", "深证", "创业板", "科创板", "北证", "两市", "涨停",
            "跌停", "A股", "沪深300"],
    "能源": ["原油", "WTI", "布伦特", "汽油", "柴油", "天然气", "OPEC", "油价", "动力煤"],
    "贵金属": ["黄金", "白银", "COMEX", "金价", "银价"],
    "工业金属": ["铜价", "电解铜", "铝价", "锌价", "镍价", "锂价", "稀土", "螺纹钢", "铁矿石"],
    "农产品": ["大豆", "玉米", "小麦", "生猪", "粮食", "收割", "种植", "豆粕"],
    "汇率": ["中间价", "人民币对美元", "汇率", "离岸", "在岸", "美元指数"],
    "利率": ["逆回购", "MLF", "隔夜", "同业", "回购", "流动性", "货币市场", "拆借", "降息"],
    "债市": ["国债", "收益率", "信用债", "城投债"],
    "楼市": ["楼市", "房地产", "房企", "二手房", "新房", "限购", "土地出让"],
    "汽车": ["汽车", "整车", "新能源车", "车企"],
    "政策": ["新规", "办法", "条例", "细则", "施行", "印发", "部署", "座谈会"],
}

# 板块 → 族。同族的板块互不判错（读者认为它们本来就该在一起）。
ASSET_FAMILY = {
    "美股": "美国科技股", "半导体": "美国科技股",
    "A股": "中国股市",
    "能源": "商品", "贵金属": "商品", "工业金属": "商品", "农产品": "商品",
    "汇率": "利率汇率", "利率": "利率汇率", "债市": "利率汇率",
    "楼市": "楼市", "汽车": "汽车", "政策": "政策",
}


def _families_of(text):
    """一段文本命中的「族」集合。归不出族返回空集，调用方据此跳过。"""
    fams = set()
    for cls, words in ASSET_WORDS.items():
        if any(w in text for w in words):
            fams.add(ASSET_FAMILY[cls])
    return fams


# ---------- 6n 的三个纯函数（2026-12-08，措施 55） ----------
# 为什么拆成纯函数：6f 那次教训——判据写在 check() 里就只能整篇跑，
# 边界样本必须造整篇 md 才能测。拆出来之后切片样本直接喂，一格一组。

_NUM_UNIT = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(万亿|亿|万)?")
_UNIT_MULT = {"万亿": 1e12, "亿": 1e8, "万": 1e4}
# 强标识符：带字母的型号（CR450／VVER-1200／C919／H200），或带小数的数（3655.31）。
# 不用「纯整数」——"12月8日""第5条"这类日期序号遍地都是，会把分母冲垮。
_SKIM_ID = re.compile(r"[A-Za-z]{2,}[\-]?\d[\w.\-]*|\d+\.\d+")


def _skim_norm(t):
    """去掉所有非中英文数字的字符，用于「这个标识符在不在正文里」的判定。"""
    return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", t)


def _skim_vals(t):
    """抽出文本里的数值，按 万亿/亿/万 归一化成同一个量纲。"""
    out = []
    for m in _NUM_UNIT.finditer(t):
        try:
            v = float(m.group(1).replace(",", ""))
        except ValueError:
            continue
        if m.group(2):
            v *= _UNIT_MULT[m.group(2)]
        out.append(v)
    return out


def _skim_keyvals(t):
    """只留「有信息量」的数额：≥100 且不是 1900—2100 的整数年份。

    为什么要剔年份：2024、2026 这类数在正文里必然出现（文末声明就有），
    拿它当"找到了"等于白送一道门。
    """
    out = []
    for v in _skim_vals(t):
        if 1900 <= v <= 2100 and abs(v - round(v)) < 1e-9:
            continue
        if v >= 100:
            out.append(v)
    return out


def _skim_vmatch(a, bs, tol=0.01):
    """数值相同即命中，容忍 1% 误差——同一数字在速览与正文常一处写"1.48 万亿"、
    另一处写"14786 亿元"，归一化后差 0.3%，不放宽容忍就会天天误报。"""
    for b in bs:
        if b and abs(a - b) / max(abs(a), abs(b)) <= tol:
            return True
    return False


def _skim_grams(t, n=4):
    t = _skim_norm(t)
    return set(t[i:i + n] for i in range(len(t) - n + 1))


def skim_orphans(skim_items, entries, cov_min=None):
    """6n 的纯函数实现：找出「速览提了、正文里找不到」的条目。

    参数
        skim_items : 速览条目正文列表（已去掉序号）
        entries    : 正文条目正文列表（以 `- ` 开头的行）
        cov_min    : 4-gram 重合度下限，默认取模块常量

    返回 [(序号, 条目正文, 诊断)]，序号从 1 起。空列表＝全部对得上。

    四道门的设计（2026-12-08 由 377 条速览条目全量回放定）：
        第①道 同链接：345/377 条速览与正文引同一原文，本道直接放行 91%。
        第②道 强标识符：CR450、VVER-1200、3655.31 这类，正文里出现即算对应。
        第③道 关键数额：同上，按万亿/亿/万归一化后比，避免"1.48 万亿"对
                "14786 亿元"判成两条不同新闻。
        第④道 4-gram 重合：兜住"改写幅度大但没有专有标识"的条目。
    四道全不成立才报——377 条里只剩 1 条（12-06 早报 CR450），见措施 55。
    """
    if cov_min is None:
        cov_min = SKIM_COV_MIN
    body_txt = "\n".join(entries)
    body_norm = _skim_norm(body_txt)
    body_kv = _skim_keyvals(body_txt)
    body_grams = [_skim_grams(e) for e in entries]

    out = []
    for idx, it in enumerate(skim_items, 1):
        # ① 同链接：速览给的那条原文在正文里也出现过
        urls = re.findall(r"\((https?://[^)\s]+)\)", it)
        if any(u in body_txt for u in urls):
            continue
        # 只拿加粗主干做判定——序号、括注的媒体名与时间会稀释重合度
        m = re.search(r"\*\*(.+?)\*\*", it)
        core = m.group(1) if m else it
        # ② 强标识符
        ids = [x for x in _SKIM_ID.findall(core) if len(_skim_norm(x)) >= 4]
        if any(_skim_norm(x) in body_norm for x in ids):
            continue
        # ③ 关键数额
        kv = _skim_keyvals(core)
        if kv and any(_skim_vmatch(a, body_kv) for a in kv):
            continue
        # ④ 单条正文的最大 4-gram 重合度
        g = _skim_grams(core)
        cov = 0.0
        if g:
            cov = max((sum(1 for x in g if x in e) / len(g) for e in body_grams),
                      default=0.0)
        if cov >= cov_min:
            continue
        out.append((idx, core.strip(), f"链接、标识符、数额、文字重合（{cov:.0%}）四项均未命中"))
    return out


def _topic_mismatch(body, titles):
    """6f 的纯函数实现：共用链接与实际标题「资产族」错配检测。

    输入：body＝成稿正文；titles＝{url: 实际标题}。
    输出：[(url, 标题, 首个不搭条目, 共用条目数, 不搭条数)]，空表示无错配。
    独立成函数是为了能用边界样本测——判定一改，样本立刻证伪（措施 32）。

    判据（三条同时满足才报，任一不满足即放行）：
      ① 同一链接被 ≥2 个正文条目共用（速览不计，它是索引）；
      ② 标题能归出族（否则说明太泛，判不了，跳过）；
      ③ 某条目的族与标题的族**完全不相交**，且该条目也能归出族。
    条目挂多链时不归因，跳过——宁可漏报，不可误杀。
    """
    out = []
    secs = list(re.finditer(r"^##\s+[一二三四五六七八九十]+、", body, flags=re.M))
    nonskim = body[secs[1].start():] if len(secs) > 1 else body
    entry = {}
    for line in nonskim.split("\n"):
        if not (line.startswith("- ") or re.match(r"^\d+\. ", line)):
            continue
        us = [u.rstrip("。，、；") for u in
              re.findall(r"\((https?://[^)\s]+)\)", line)]
        if not us:
            continue
        for u in set(us):
            entry.setdefault(u, []).append(line)
    for u, lines in entry.items():
        if len(lines) < 2:
            continue
        t = titles.get(u)
        if not t:
            continue
        tf = _families_of(t)
        if not tf:
            continue                      # 标题归不出族，判不了，跳过
        bad = []
        for line in lines:
            if len(re.findall(r"\((https?://[^)\s]+)\)", line)) != 1:
                continue                  # 该行挂多链，不归因（不误杀）
            plain = re.sub(r"\((https?://[^)\s]+)\)", "", line)
            plain = re.sub(r"\[([^\]]*)\]", r"\1", plain)
            plain = re.sub(r"[*`#>]", "", plain)
            itf = _families_of(plain)
            if itf and not (itf & tf):
                bad.append(plain.strip())
        if bad:
            out.append((u, t, bad[0], len(lines), len(bad)))
    return out


# ---------- 6g 的阈值与纯函数（2026-12-03，措施 35） ----------
# 背景：12-03 晚报一条东财链接被 **12 个正文条目**共用。该链接实际标题是
# 《12月3日晚间沪深上市公司重大事项公告最新快递》——一份几十条公告的汇总页，
# 天然无法为「数据港定增」或「南网储能抽蓄」任一条作证。读者点"金钼股份收购"
# 会落到整篇公告清单里，等于没有出处。
# **6d／6e 双双放行，只因「最新快递」这四个字不在 AGG_PAT 里。**
#
# 这是本月第三次栽在"词表靠穷举"上（前两次：措施 23 的"经纬早班车"、
# 措施 32 的 v1/v2 判据）。词表永远补不完——**凡是判据形状是"标题像不像 X"，
# 就一定会被 X' 绕过**。故本条不再看标题，只看结构：
#   同一链接被 N 个**正文条目**共用。N 越大，越不可能是"一条新闻的多项数据"。
#
# 阈值取 8 的依据（全量 34 期实测分布，09:30 复核）：
#   历史最大复用值＝2,2,2,2,2,2,3×8,4×6,5,6,6,6,7,7,7,7,7,10,12,24
#   · ≥8 仅 4 期：11-23 早报 7（未触发）／11-24 晚报 10／11-28 早报 24／
#     12-03 晚报 12。其中 3 期经人工核对**全是同一形态**：官方公报、汇编早餐、
#     公告清单——都该报。
#   · 取 8 而非 7：7 那一档有 5 期，多是「同一政策的多条分项」（如降费五项、
#     做市细则三条），这类共用同一条官方发布**是合理的**，报出来就是误杀。
#   · 取 7 的代价是 4 期误报换 0 收益；取 8 恰好把"7 条分项"与"8 条以上汇编"分开。
SHARE_B_THRESHOLD = 8


def _share_entries(body):
    """按「正文条目」统计每条链接被几个条目共用。速览不计（它是索引，不是条目）。

    返回 {url: (条目数, 首条样例)}。一行挂多链时每个链都计数——
    这与 6f 的"多链不归因"不同：这里问的是"这条链被多少条用了"，
    链接本身是计数对象，不涉及把条目归给哪条链。
    """
    secs = list(re.finditer(r"^##\s+[一二三四五六七八九十]+、", body, flags=re.M))
    nonskim = body[secs[1].start():] if len(secs) > 1 else body
    cnt = {}
    for line in nonskim.split("\n"):
        if not (line.startswith("- ") or re.match(r"^\d+\. ", line)):
            continue
        for u in set(re.findall(r"\((https?://[^)\s]+)\)", line)):
            u = u.rstrip("。，、；")
            n, sample = cnt.get(u, (0, ""))
            if not sample:
                s = re.sub(r"\((https?://[^)\s]+)\)", "", line)
                s = re.sub(r"\*+", "", s).lstrip("- ").strip()
                sample = s[:34]
            cnt[u] = (n + 1, sample)
    return cnt


def check(path):
    issues = []
    warns = []
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    body = strip_code(raw)
    name = os.path.basename(path)

    # ---------- 1. 标题四项 ----------
    h1 = ""
    for line in raw.splitlines():
        if line.startswith("# "):
            h1 = line[2:].strip()
            break
    if not h1:
        issues.append(("A", "标题", "缺少一级标题"))
    else:
        if not re.search(r"20\d{2}年\d{1,2}月\d{1,2}日", h1):
            issues.append(("A", "标题", f"标题缺公历年月日：{h1}"))
        if not re.search(r"星期[一二三四五六日天]", h1):
            if re.search(r"周[一二三四五六日天]", h1):
                issues.append(("B", "标题", f"星期写作「周X」，规范要求「星期X」：{h1}"))
            else:
                issues.append(("A", "标题", f"标题缺星期：{h1}"))
        if re.search(r"星期天", h1):
            issues.append(("B", "标题", "星期写作「星期天」，规范要求「星期日」"))
        if "农历" not in h1:
            issues.append(("A", "标题", f"标题缺农历：{h1}"))
        if not re.search(r"(早|午|晚)报", h1):
            issues.append(("A", "标题", f"标题缺刊名（早/午/晚报）：{h1}"))

    # ---------- 1b. 标题日历核算 ----------
    import datetime
    dm = re.search(r"(20\d{2})年(\d{1,2})月(\d{1,2})日", h1)
    ty, tmo, td = (int(dm.group(1)), int(dm.group(2)), int(dm.group(3))) if dm else (None, None, None)
    if ty:
        try:
            wd = datetime.date(ty, tmo, td).weekday()
        except ValueError:
            wd = -1
        wm = re.search(r"星期([一二三四五六日天])", h1)
        if wd >= 0 and wm:
            expect = WEEK_MAP[wd]
            got = "日" if wm.group(1) == "天" else wm.group(1)
            if got != expect:
                issues.append(("A", "标题",
                               f"标题 {ty}-{tmo}-{td} 实为星期{expect}，稿中写「星期{got}」"))
        ltxt, lset = calc_lunar(ty, tmo, td)
        if ltxt and not any(s in h1 for s in lset):
            warns.append(("B", "标题", f"农历按实历应为「{ltxt}」，标题未见该写法"))

    m = re.search(r"(早|午|晚)报", h1)
    kname = m.group(1) if m else None

    # ---------- 2. 十节结构 ----------
    found = []
    for sec in SECTIONS:
        if sec == "速览":
            pat = rf"^#{{2,3}}\s*([{CN_NUM}]+)[、\.]\s*(?:[早午晚]报)?速览"
        else:
            pat = rf"^#{{2,3}}\s*([{CN_NUM}]+)[、\.]\s*{sec}"
        mm = re.search(pat, body, flags=re.M)
        found.append((sec, mm.start() if mm else -1, mm.group(1) if mm else ""))
    missing = [s for s, p, _ in found if p < 0]
    if missing:
        issues.append(("A", "结构", f"缺节：{'、'.join(missing)}"))
    present = [(s, p) for s, p, _ in found if p >= 0]
    if present != sorted(present, key=lambda x: x[1]):
        issues.append(("A", "结构", "十节顺序被调换"))
    EXPECT = list(CN_NUM[:10])
    for idx, (s, p, num) in enumerate([x for x in found if x[1] >= 0]):
        if num != EXPECT[idx]:
            issues.append(("A", "结构", f"「{s}」编号为「{num}」，应为「{EXPECT[idx]}」"))
    if kname and present and present[0][0] == "速览":
        if not re.search(rf"^#{{2,3}}\s*一[、\.]\s*{kname}报速览", body, flags=re.M):
            warns.append(("B", "结构", f"第一节宜写作「一、{kname}报速览」"))
    if re.search(r"要闻速览", body):
        issues.append(("B", "结构", "残留旧称「要闻速览」"))

    # ---------- 3. 编制说明残留 ----------
    if re.search(r"(编制说明|本刊说明|编辑说明)", body[:1200]):
        issues.append(("A", "刊头", "刊头出现编制说明段落（应内控留档，不入正文）"))
    if re.search(r"^\s*(?:\*\*)?(编制说明|编辑说明)(?:\*\*)?[：:]", body, flags=re.M):
        issues.append(("A", "正文", "正文仍含「编制说明：」段落"))

    # ---------- 4. 文末声明与窗口 ----------
    if "本期严格执行" not in body:
        issues.append(("B", "文末", "缺文末声明"))
    m2 = re.search(r"本期严格执行.*?(\d+)\s*条唯一链接", body, flags=re.S)
    claimed = int(m2.group(1)) if m2 else None

    CLOSE = {"早": "08:00", "午": "12:30", "晚": "21:00"}
    if kname:
        wmm = re.search(r"(\d{2}:\d{2})\s*[—\-–~至]\s*(?:\d{1,2}月\d{1,2}日\s*)?(\d{2}:\d{2})", body)
        if wmm:
            if wmm.group(2) != CLOSE[kname]:
                issues.append(("A", "窗口",
                               f"{kname}报窗口终点为 {wmm.group(2)}，应为 {CLOSE[kname]}（窗口终点＝签发时刻）"))
        else:
            warns.append(("C", "文末", "文末声明未找到可解析的窗口起止时间"))

    if ty and kname == "早":
        try:
            wd2 = datetime.date(ty, tmo, td).weekday()
        except ValueError:
            wd2 = -1
        if wd2 == 0:
            if not re.search(r"\d{1,2}月\d{1,2}日\s*21:00\s*[—\-–~至]", body):
                issues.append(("A", "窗口", "周一早报窗口起点应为上周五 21:00"))
        elif wd2 >= 0:
            if not re.search(r"\d{1,2}月\d{1,2}日\s*18:00\s*[—\-–~至]", body) and \
                    not re.search(r"(前一日|昨日)\s*18:00\s*[—\-–~至]", body):
                warns.append(("B", "窗口", "平日早报窗口起点应为前一日 18:00"))

    # ---------- 5. 速览硬指标 ----------
    items = []
    if len(present) >= 2:
        sl_text = body[present[0][1]:present[1][1]]
    elif present:
        sl_text = body[present[0][1]:]
    else:
        sl_text = ""
    items = re.findall(r"^\s*(?:\d+[\.、]|[-*])\s+(.+)$", sl_text, flags=re.M)
    items = [x for x in items if len(x.strip()) > 10]
    if items:
        if not (6 <= len(items) <= 8):
            issues.append(("B", "速览", f"条数 {len(items)}，应为 6—8 条"))
        for idx, it in enumerate(items, 1):
            # 【口径统一 v2.8】2026-12-04 措施 36。
            # 原先这里是 `\*\*|__|\*`，而 8k 用 `\*\*|__|[*`>]`，两套差在
            # 反引号与 `>`。实测同一句话速览量 21 字、8k 量 18 字——
            # 正是本文件 8k 注释里写着要避免的"一样长两样算"。
            # 以前没暴露只因稿子恰好没用这两个符号，不是口径没问题。
            # 现统一走 textmetric.plain_len()，全项目只有一个口径。
            chars = plain_len(it)
            if chars > 80:
                warns.append(("B", "速览", f"第{idx}条 {chars} 字，超 80 字硬上限（规范为 40—70，此项须重写）"))
            elif chars > 70:
                # 2026-11-24 修正：规范 5.1.1 定 40—70 字、硬上限 80，旧版按 80 放行
                # 导致 71—80 区间成为盲区（实测 7 期有 2 条落此区间未被报出）。
                # 现按规范门限 70 判定，71—80 报 B 级；80 以上单列硬上限，便于分级处置。
                warns.append(("B", "速览", f"第{idx}条 {chars} 字，超 70 字规范上限（硬上限 80）"))
            elif chars < 40:
                # 规范下限 40；旧版按 35 放行，35—39 亦为盲区
                warns.append(("B", "速览", f"第{idx}条 {chars} 字，低于 40 字下限"))
        if sl_text.count("**") < 4:
            warns.append(("C", "速览", "加粗主干不足，速览应以 **加粗主干** 起句"))

    # ---------- 6. 来源标注 ----------
    src_n = len(re.findall(r"来源[：:]", body))
    link_n = len(re.findall(r"\[[^\]]+\]\(https?://", body))
    if link_n == 0:
        issues.append(("A", "来源", "全文无可点击原文链接"))
    for bad in ["](http://)", "](https://)", "](链接)", "(url)"]:
        if bad in body:
            issues.append(("A", "来源", f"存在占位或空链接：{bad}"))

    # ---------- 6b. 来源名—域名对照 ----------
    all_media = set()
    for v in DOMAIN_MEDIA.values():
        all_media.update(v)
    seen_src_warn = set()
    for nm, url in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", body):
        host = re.sub(r"^https?://", "", url).split("/")[0].lower()

        # D 级自媒体当来源：违反《信源库》第六部分，B 级
        if host.endswith("mp.weixin.qq.com"):
            key = ("wx", nm)
            if key not in seen_src_warn:
                seen_src_warn.add(key)
                issues.append(("B", "来源",
                               f"链接指向微信公众号（D 级，不可作事实来源）：「{nm}」——须回溯至原发媒体"))
            continue

        allowed = []
        for dom, medias in DOMAIN_MEDIA.items():
            if host.endswith(dom):
                allowed = medias
                break
        if not allowed:
            continue
        segs = [s.strip() for s in re.split(r"[·・/／、|｜]", nm) if s.strip()]
        if any(any(a in s or s in a for a in allowed) for s in segs):
            continue
        # 来源名首段为已知媒体 → 属"转载未标平台"，非错配
        key = (host, nm)
        if key in seen_src_warn:
            continue
        seen_src_warn.add(key)
        if any(s in a or a in s for a in all_media for s in segs[:1]):
            warns.append(("C", "来源",
                          f"「{nm}」为转载，未标平台后缀（该域名对应 {allowed[0]}）"
                          f"，规范要求写作「{nm}·{allowed[0]}」"))
        else:
            warns.append(("C", "来源",
                          f"来源名「{nm}」与域名 {host} 疑不匹配（该域名通常对应：{allowed[0]}）"))

    # ---------- 6c. 链接复用 ----------
    counter = {}
    for u in re.findall(r"\((https?://[^)\s]+)\)", body):
        u = u.rstrip("。，、；")
        counter[u] = counter.get(u, 0) + 1
    for u, c in sorted(counter.items(), key=lambda x: -x[1]):
        if c >= 4:
            warns.append(("C", "来源", f"同一链接复用 {c} 处，请确认每处确为同一出处：{u[:70]}"))

    # ---------- 6d. 早餐／汇总类来源当出处（2026-11-28 新增） ----------
    # 背景：「陆家嘴财经早餐」一条链接被 25 个条目共用，串起央行规定、茅台分红、
    # 丰田销量、韩国法案——读者点开"茅台分红"看到的是整篇几十条汇总，等于没有出处。
    # 这类源是**二手汇编**：一条链接含几十条消息，天然无法为单条作证。
    # 原判 C 级"请确认每处确为同一出处"太轻——25 处共用不是"请确认"的范畴，
    # 是来源标注失效。改为：同一条早餐源链接被 ≥3 个条目共用即判 B 级。
    # 规范依据：《信源库》第六部分"聚合与搜索页不可作为事实来源"。
    # 关键词取舍说明：为什么不含"日报"——「证券日报」「经济日报」「中国日报」
# 都是正规媒体，含"日报"二字但绝非汇编源。实测加入"日报"会把证券日报
# 的一链多条误判为汇总源（负向样本第 8 组）。汇总源的特征是**"早餐""盘前"
# "速览""汇总"这类时间性或汇编性词**，不是"日报"。
    # 【2026-12-01 补词】实测漏了一类：中新经纬的「经纬早班车」。
    # 该链接被 2 条共用，一条是"美存储芯片、光通信股领涨"，另一条是
    # "伊拉克寻求将2027年原油产量配额提高至590万桶/日"——正是汇编页串多事的形态，
    # 但词表里只有「早餐／早报／早知道」，没有「早班车」，6d 与 6e 双双放行。
    # 教训：AGG_PAT 靠穷举，**漏词就是漏检**，故 6f 改成看板块归口，
    # 不再依赖标题像不像汇编（词表补不完，族关系可以）。
    AGG_PAT = r"(早餐|早报|午报|晚报|盘前|盘中|收盘|复盘|资讯汇总|消息汇总|要闻汇总|" \
              r"每日速览|一周要闻|本周要闻|财经日历|市场速递|早知道|必读|一览|" \
              r"早班车|晚班车|财经日报|市场日报)"
    agg = {}
    for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", body):
        if re.search(AGG_PAT, nm):
            agg.setdefault(u, []).append(nm)
    for u, names in sorted(agg.items(), key=lambda x: -len(x[1])):
        n = len(names)
        if n >= 3:
            issues.append(("B", "来源",
                           f"汇总类来源被 {n} 个条目共用：「{names[0]}」——"
                           f"一条链接含几十条消息，无法为单条作证，须回溯原发媒体或该条独立报道"
                           f"（{u[:56]}）"))

    # ---------- 6e. 汇总源判据看「链接实际标题」而非「标注名」（2026-11-30 新增） ----------
    # 背景：本期早报 7 条、午报 7 条条目共用同一条链接，标注名都写「新华财经」
    # 「腾讯新闻」——正是正规媒体名，6d 按标注名匹配 AGG_PAT 自然一个都抓不到。
    # 实际抓标题才看见：cnfin 那条是「国际金融市场早知道：11月30日」，
    # news.qq 那条是「财闻早知道丨融资保证金比例下限今起降至80%…」。
    # 一条「早知道」串起 OPEC+、泽连斯基、法国评级、欧央行纪要、胡塞、英国能源上限
    # 六件互不相关的事，读者点「法国评级」看到的是整篇汇总——正是措施 23 要防的形态，
    # 只是换了张「正规媒体」的脸。判据：同一条链接被 ≥2 个条目共用，且其标题命中
    # 汇编特征词 → 判 B。标题从缓存取，不另发请求（见 reg_agg_titles 的用法）。
    if kname and _agg_titles:
        # 按「正文条目」计数，不按链接出现次数——速览是正文的索引，同一条新闻
        # 在速览与正文各出现一次属正常，若按出现次数算，任何一条正文新闻都
        # 会被算成 2 次而误报（样本 3 就抓到了这个坑）。故先剔除速览节，
        # 再逐条 item 行取链接。
        secs = list(re.finditer(r"^##\s+[一二三四五六七八九十]+、", body, flags=re.M))
        nonskim = body[secs[1].start():] if len(secs) > 1 else body
        share = {}
        for line in nonskim.split("\n"):
            if not (line.startswith("- ") or re.match(r"^\d+\. ", line)):
                continue
            for u in set(re.findall(r"\((https?://[^)\s]+)\)", line)):
                share[u.rstrip("。，、；")] = share.get(u.rstrip("。，、；"), 0) + 1
        for u, c in share.items():
            t = _agg_titles.get(u)
            if not t or c < 2:
                continue
            if re.search(AGG_PAT, t):
                issues.append(("B", "来源",
                               f"同一条链接被 {c} 个条目共用，且其实际标题是汇编页"
                               f"「{t[:34]}」——标注名并非不能作数，"
                               f"链接打开是整篇汇总就无法为单条作证（{u[:52]}）"))

    # ---------- 6f. 共用链接的「内容—条目」错配（2026-12-01 新增，措施 32） ----------
    # 背景：6e 判的是"链接标题像不像汇编页"。12-01 早报那条被 5 个条目共用的
    # 凤凰链接，实际标题是《美股存储芯片龙头，联袂上涨》——**是正常专文，不像汇编**，
    # 6e 与 6d 双双放行。但它被用来支撑的 5 条里，有"商品市场：WTI原油跌0.82%、
    # COMEX黄金跌0.42%、COMEX白银11月累跌12.12%"——**一篇讲美股芯片股的稿子，
    # 不是这条商品行情的出处**。读者点"商品市场"看到的是芯片股，等于没有出处。
    # 根因与 6e 同源却更深一层：6e 只问"链接本身是不是汇编"，没问
    # "**这条链接配得上它支撑的这一条吗**"。判据不能只靠标题，要靠条目与标题的
    # 话题重合度：共用条目里，若有条目的**主干词在标题中一个都不出现**，即判 B。
    #
    # 取词规则（宁可漏报，不可误杀）：
    #   · 从条目正文取中文词组（2—6 字）作候选，剔除虚词与行情套话；
    #   · 与标题做二字符 bigram 重合，重合为零才算"完全不搭"；
    #   · 同一链接下只要有 ≥1 条与标题零重合，且该链接被 ≥2 条共用 → 报 B。
    # 正向样本（必须放行）：专文被多条共用且内容同源（同一条新闻的分项数据）、
    #   标题短到取不出 bigram、条目主干词与标题同义换字。
    if kname and _agg_titles:
        for u, t, plain, n, nb in _topic_mismatch(body, _agg_titles):
            issues.append(("B", "来源",
                           f"共用链接与实际标题不搭：该链接被 {n} 个条目共用，"
                           f"其中 {nb} 条与标题无关；实际标题是「{t[:30]}」，"
                           f"但本条讲的是「{plain[:34]}…」——点开看不到本条出处"
                           f"（{u[:48]}）"))

    # ---------- 6g. 一条链接被 N 个正文条目共用（2026-12-03 新增，措施 35） ----------
    # 判据只看结构（N≥8），不看标题词表——理由见 SHARE_B_THRESHOLD 上方的长注释。
    # 与 6c 的分工：6c 从 ≥4 起报 **C 级**（"请确认每处确为同一出处"），是提示；
    # 本条从 ≥8 起报 **B 级**，是"这条来源已失效，必须去拆专文"。
    for u, (n, sample) in sorted(_share_entries(body).items(), key=lambda x: -x[1][0]):
        if n >= SHARE_B_THRESHOLD:
            issues.append(("B", "来源",
                           f"同一条链接被 {n} 个正文条目共用——来源已失效，"
                           f"读者点开任一条都会落到同一页汇总（首条为「{sample}…」），"
                           f"须逐条回溯原发媒体或拆成独立报道（{u[:52]}）"))

    # ---------- 6h. 东方财富汇编栏目当出处（2026-12-04 新增，措施 42） ----------
    # 背景：东财接入八源后（见《信源库》4.3 专章），六个每日准点栏目进了工具链。
    # 6d/6e 的 AGG_PAT 靠穷举标题词，实测对东财五栏目**三处失配**：
    #   · 「12月3日晚间沪深上市公司重大事项公告最新快递」——无"汇总/速览/早餐"，
    #     词表放行，但它是几十条公告的汇编页；
    #   · 「12月3日晚间央视新闻联播要闻集锦」——"集锦"不在词表，同样放行；
    #   · 「【盘中播报】国芯科技盘中涨停」——命中"盘中"，但这是**单条快讯**，
    #     标题即事实、可直接作来源，属**误杀**。
    # 教训与 6e 同源：词表补不完。故本条改为**按栏目归口**判定——不看标题像不像
    # 汇编，看它是不是那五个已知的东财汇编栏目之一；栏目白名单由 emfeed.py 的
    # column id 反查得到，是确定关系而非启发式。
    #
    # 判据分两路：
    #   ① 链接实际标题（--links 验活后有缓存）命中东财汇编栏目名 → 报 B；
    #   ② 标注名含「东方财富·财经早餐／晚报／公告速递／新闻联播／利好消息」等
    #      栏目词 → 报 B（无缓存时仍能拦，标注名是人写的，可信度够）。
    #   两条都只对 eastmoney.com 域名生效，避免误伤同名的其他媒体栏目。
    em_hits = {}
    for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", body):
        if not EM_HOST.search(u):
            continue
        by_name = bool(EM_AGG_NAME.search(nm))
        by_title = bool(EM_AGG_TITLE.search(_agg_titles.get(u, "") or ""))
        if by_name or by_title:
            em_hits.setdefault(u, []).append((nm, by_title))
    for u, rows in sorted(em_hits.items(), key=lambda x: -len(x[1])):
        nm, by_title = rows[0]
        how = "链接实际标题" if by_title else "标注名"
        issues.append(("B", "来源",
                       f"东方财富汇编栏目被当作出处（据{how}判定，共 {len(rows)} 处）："
                       f"「{nm[:26]}」——东财早餐／晚报／公告快递／联播集锦／利好一览"
                       f"均为每日汇编页，一条链接含几十条消息，无法为单条作证；"
                       f"须回溯该条原发媒体或独立报道（{u[:50]}）"))

    # ---------- 6i. 转载平台冒充原发媒体（2026-12-04 新增，措施 44） ----------
    # 背景：全量梳理信源时发现——35 篇稿件 2330 条链接中，news.qq.com 占 461 次
    # （19.8%），是**单一最大来源**；而《信源库》从未收录腾讯新闻，
    # 机检 DOMAIN_MEDIA 却把 qq.com 映射成正规媒体「腾讯新闻」。
    # 逐条抓取核实（40 条抽样）：**27 条是转载（67.5%）**，真实作者被标注名抹掉——
    #   央视财经 / 华尔街见闻 / 北京商报 / 每日经济新闻 / 证券日报 / 财联社 /
    #   IT之家 / 新京报 / 中国日报网 / 中国军网 / Wind万得
    # 另有 13 条是腾讯自采（「新闻妹」「财经助手」），属可用的正规源。
    # 判据：标注名**只写平台名**（不含「·原发媒体」后缀）且域名属转载平台 → 报 B。
    # 腾讯新闻自采的账号名不是媒体名，不算转载，但**也不得标成「腾讯新闻」冒充原发**
    # ——统一要求写清是自采还是转载。
    #
    # 为什么必须拦：读者点「腾讯新闻」以为看到原发，实际是二手转载；
    # 交叉核实规则 8.2「两个来源不得互相转载」会因此失效——
    # 两条都标「腾讯新闻」的链接，可能同源于一篇央视稿，被当成双源印证。
    # 判据分两路，**优先用实测作者**：
    #   ① 有作者缓存（--links 验活后回填）→ 按真实作者判：
    #        · 作者是别家媒体 → 转载冒充，报 B（准确，无误杀）
    #        · 作者在腾讯自采白名单 → 合规正规源，放行
    #   ② 无作者缓存（裸机检／返工重跑）→ 退回按标注名判，报 B。
    # 【2026-12-04 实测】初版只用标注名判，把 13 条腾讯自采（占 32.5%）一并误拦。
    # 标注名是人写的、作者是页面里实测的——**能用实测就不用推断**。
    # 裸机检仍会误报自采，故告警文案须写明"跑 --links 可精确判定"。
    repost_hits = {}
    for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", body):
        if not REPOST_HOST.search(u):
            continue
        nm = nm.strip()
        if "·" in nm or "・" in nm:
            continue                       # 已标「原发媒体·平台」，合规
        if not REPOST_BARE_NAME.fullmatch(nm):
            continue
        author = _page_authors.get(u)
        if author and author in TENCENT_OWN_ACCOUNTS:
            continue                       # 腾讯自采，正规源，放行
        repost_hits.setdefault(u, []).append((nm, author))
    for u, rows in sorted(repost_hits.items(), key=lambda x: -len(x[1])):
        nm, author = rows[0]
        if author:
            msg = (f"转载平台被标成原发媒体：「{nm}」——该页真实作者是"
                   f"「{author}」，属转载。须改标「{author}·腾讯新闻」，"
                   f"否则交叉核实的「两源独立」会失效")
        else:
            msg = (f"转载平台被标成原发媒体：「{nm}」——news.qq.com 实测 40 条抽样中"
                   f"27 条为转载（真实作者为央视财经／华尔街见闻／证券日报等），"
                   f"13 条为腾讯自采。**跑 --links 可按页面真实作者精确判定**，"
                   f"确认自采则保留、确认转载则改标「原发媒体·腾讯新闻」")
        issues.append(("B", "来源", f"{msg}（{u[:50]}）"))

    # ---------- 6j. 标注名与页面真实作者不符（2026-12-04 新增，措施 45） ----------
    # 背景：6i 只拦"标注名是纯平台名"。但实测发现更深一层——
    # **标注名写了媒体名、却与页面真实作者不是同一家**：
    #   标「财联社」  实际「华尔街见闻」／「科创板日报」
    #   标「界面新闻·腾讯新闻」  实际「新闻妹」（腾讯自采）
    # 12 月稿件逐条核实 127 条，**67 条不符（52.8%）**。
    # 这比 6i 更严重：6i 是"没写作者"，6j 是"写了，但写错了"。
    # 读者按标注名去查证，会查错媒体；交叉核实的"两源独立"同样失效。
    #
    # 判据：标注名去掉平台后缀后，与页面真实作者既不相同、也无包含关系 → 报 B。
    # 容忍：标注名与作者是同一集团的子栏目（如「财联社」vs「科创板日报」由财联社运营）
    #   ——但实测这类恰恰最易误判，故**不自动放行**，仍报 B 交人工确认。
    #   宁可多报一条让人看一眼，不可放过写错的来源名。
    if _page_authors:
        mismatch = {}
        for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", body):
            if not REPOST_HOST.search(u):
                continue
            author = _page_authors.get(u)
            if not author:
                continue
            base = re.split(r"[·・]", nm.strip())[0].strip()
            if not base:
                continue
            # 【2026-12-04 实测修正】标注名本身是平台名、而作者是平台自采账号
            # （「腾讯新闻」vs「新闻妹」）→ 合规，放行。
            # 初版漏了这条，把 4 条自采全部误报。
            if (REPOST_BARE_NAME.fullmatch(base)
                    and author in TENCENT_OWN_ACCOUNTS):
                continue
            # 相同或互为包含（"央视财经" vs "央视财经频道"）→ 放行
            if base == author or base in author or author in base:
                continue
            mismatch.setdefault(u, (base, author, nm))
        for u, (base, author, nm) in sorted(mismatch.items()):
            issues.append(("B", "来源",
                           f"标注名与页面真实作者不符：标「{base}」，"
                           f"该页实际作者是「{author}」——来源错标，"
                           f"读者按标注名查证会查错媒体；"
                           f"须核实后改标（{u[:50]}）"))

    # ---------- 6k. 公司公告类条目缺法定披露原文（2026-12-04 新增，措施 47） ----------
    # 背景见常量区 COMP_ANN 注释。制度与三刊 Prompt 都写「公告以交易所原文为准」，
    # 但实测 45 条 A 股公告类条目中 44 条（97.8%）只有媒体转述。
    # 巨潮接口已实测可用（cnfeed.py），可直接给 PDF 原文直链，不必回溯——
    # 这条检查的作用是**把"该配原文"这件事在成稿前拦出来**，而不是事后复盘才发现。
    #
    # 判 B 不判 A：公告原文缺失属"可回补的规范问题"，
    # 拦成 A 会让编辑为过检而删条目——那比缺链接更糟（漏采）。
    ann_miss = []
    for ln in body.split("\n"):
        if not ln.strip():
            continue
        links = re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", ln)
        if not links or not COMP_ANN.search(ln):
            continue
        if EXCL_ANN.search(ln):
            continue                       # 货币政策／海外／监管会议，非公司公告
        if not (A_CODE.search(ln) or A_BOLD.search(ln)):
            continue                       # 认不出 A 股主体，不猜
        if any(ANN_ORIGIN.search(u) for _nm, u in links):
            continue                       # 已附原文
        nm = links[0][0].strip()
        m = A_BOLD.search(ln) or A_CODE.search(ln)
        who = m.group(1) if m and m.lastindex else m.group(0)
        ann_miss.append((who, nm, ln.strip()[:60]))
    for who, nm, head in ann_miss[:12]:
        issues.append(("B", "来源",
                       f"公告类条目缺法定披露原文：「{who}」——现仅引「{nm}」转述。"
                       f"公告以巨潮/交易所原文为准，金额与股数经转手易失真；"
                       f"可用 `python cnfeed.py --code <代码>` 取 PDF 直链"
                       f"（{head[:44]}）"))
    if len(ann_miss) > 12:
        issues.append(("B", "来源",
                       f"另有 {len(ann_miss) - 12} 条公告类条目同样缺法定披露原文"))

    # ---------- 6l. 官方机构标注被替换为非官方域名（2026-12-05 新增，措施 49） ----------
    # 背景见常量区 OFFICIAL_ORG 注释。6i/6j 管「媒体名标错」，6l 管
    # 「把 S 级官方原文换成第三方页面」——后者读者看到的是二手转述，更严重。
    #
    # 判 B 不判 A：官方原文缺失属"可回补的规范问题"，
    # 拦成 A 会让编辑为过检而删条目——那比缺链接更糟（漏采）。
    off_miss = []
    for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", body):
        if not claims_official(nm):
            continue                       # 标注名没声称官方，不归 6l 管
        if is_official_domain(u):
            continue                       # 确实是官方域名（含子域名），放行
        off_miss.append((nm.strip(), u))
    for nm, u in off_miss[:10]:
        issues.append(("B", "来源",
                       f"6l 标注名声称官方机构「{nm}」但域名非官方：{u[:60]}——"
                       f"官方原文为最高效力（《信源库》2.1/2.2），"
                       f"数字须逐字比对原文；请改引官网或交易所/巨潮原文"))
    if len(off_miss) > 10:
        issues.append(("B", "来源",
                       f"6l 另有 {len(off_miss) - 10} 条标注名声称官方机构但域名非官方"))

    # ---------- 6d-2. 汇编源跨刊黑名单（2026-12-05 加严，措施 49） ----------
    # 6d 原判据按单篇计数 ≥3，跨刊单条复用会被放行。
    # 实测 26 条「陆家嘴财经早餐」同一 URL，午报与 11-30 早报各 1 条均被放行。
    # 黑名单命中即判 B，不再看计数。只加严不放宽。
    bl_hit = []
    for nm, u in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", body):
        if is_agg_blacklisted(u):
            bl_hit.append((nm.strip(), u))
    for nm, u in bl_hit[:10]:
        issues.append(("B", "来源",
                       f"6d 汇编源黑名单：「{nm}」引用了已确认的汇编源链接——"
                       f"一条链接含几十条消息，无法为单条作证，须回溯原发媒体"
                       f"或该条独立报道（{u[:56]}）"))
    if len(bl_hit) > 10:
        issues.append(("B", "来源",
                       f"6d 另有 {len(bl_hit) - 10} 处引用汇编源黑名单链接"))

    # ---------- 6m. 正文条目缺「来源：」标注（2026-12-07 新增，措施 54） ----------
    # 为什么要有这一项（今日实况）：
    #   12-07 早报 44 条正文，`来源：` 出现 **0 次**；午报 57/57、晚报 59/59 全带。
    #   同日 `selfcheck` 对早报输出「A 级 0、B 级 2」，那 2 条 B 是腾讯转载页标注，
    #   **与来源缺失无关**；`daybrief` 第一节也照样印「来源 0」，照印不误、
    #   不做任何判定。留痕单「本期基本盘」里「来源标注 | 0 处」白纸黑字印着，
    #   三处读数端都看见了，没有一处报错。
    #
    #   根因不是"忘了写"，是 `src_n` 这个变量**算了却没用**：
    #   selfcheck 第 731 行 `src_n = len(re.findall(r"来源[：:]", body))` 之后，
    #   全文只在第 1520 行被塞进 `stats` 当展示字段，从未参与任何 if。
    #   这与措施 49/51/53 是同一条链的第 5 段——
    #   前四段分别是「该有的行没进范围」「别处的行充作这里的行」
    #   「分母缩到分子那么大」，本段是「**算出来的数从不参与判定**」。
    #   共同点始终是一个：指标被生产出来，却不被用来做决定。
    #
    #   当日危害是实的：读者点开早报任一条，媒体名在方括号里、链接可点，
    #   但**没有「来源：」这个字段**，与午报晚报格式不一致；
    #   文末声明却写着「每条新闻来源均附可点击原文链接」。
    #   格式不统一本身即 B 级（《内容规范》来源标注格式表）。
    #
    # 判据（阈值由 45 期实测确定，见 tests/test_src54.py）：
    #   正文（第二节起）条目中带「来源：」的比例 < 0.90 即判 B。
    #   实测 45 期：42 期恰为 1.00，最低两期 0.97、0.98（个别条目为
    #   "同上"式承接），本期为 0.00。间隙极大，0.90 不会误杀。
    #   只统计第二节之后的条目——速览按规范「不写"来源："二字」，
    #   把它算进来会把每期都判成缺（《内容规范》5.1.1，实测速览 8 条）。
    body_from2 = body
    m_sec2 = re.search(r"^#{2,3}\s*二[、\.]", body, flags=re.M)
    if m_sec2:
        body_from2 = body[m_sec2.start():]
    ents_all = [l for l in body_from2.splitlines()
                if re.match(r"^\s*[-*]\s+\S", l)]
    # 条目须含可点击链接才算"新闻条目"：拆行、说明性短句、图注不算。
    ents_news = [l for l in ents_all if "](http" in l]
    ents_src = [l for l in ents_news if re.search(r"来源[：:]", l)]
    if len(ents_news) >= 5:
        ratio = len(ents_src) / len(ents_news)
        if ratio < SRC_RATIO_MIN:
            issues.append(("B", "来源",
                           f"6m 正文 {len(ents_news)} 条中仅 {len(ents_src)} 条带"
                           f"「来源：」标注（{ratio:.0%}，下限 {SRC_RATIO_MIN:.0%}）——"
                           f"多数条目只有方括号媒体名与链接、缺「来源：」字段，"
                           f"与午报晚报格式不一致；须逐条改为"
                           f"「（来源：[媒体](链接)｜见报：X月X日）」"))

    # ---------- 6n. 速览提了、正文没有（2026-12-08 新增，措施 55） ----------
    # 为什么要有这一项（今日实况）：
    #   12-06 早报速览第 5 条「CR450 动车组完成设计定型，全球最快高铁列车迈向
    #   量产」，全文只有这一处，正文十节里没有任何一条对应。速览按规范是
    #   **正文的索引**（《内容规范》5.1.1：速览给主干、细节留正文），索引指向
    #   一条不存在的正文，读者往下翻找不到，等于速览在替一条没写的新闻作证。
    #   这一条是 12-06 出的刊，12-08 才被发现——中间两天的三刊、五轮机检、
    #   一次 `--all` 全量回归都从它身上走过去了。
    #
    #   复盘卡里这条早写过两次：12-03 午报「速览第 3 条 PMI 在正文原本没有条目」，
    #   12-05 午报「速览第 8 条今日 A 股休市长期没有正文对应条」。两次都写了
    #   「把速览条目在正文逐条命中写成脚本校验项」，两次都只落在卡上。
    #   与措施 41（draftcheck）同理：**对策写进复盘卡，不等于变成工具**。
    #
    # 判据与阈值：见 skim_orphans() 的四道门。377 条速览条目全量回放，
    #   报 1 条（即 CR450 本尊），零误杀；11 月和 12 月两个库都跑过。
    #   判 B 不判 A：读者能读到正文，只是索引指向落空，不是事实错误。
    if len(items) >= 6:
        ents_body = [l for l in (body[m_sec2.start():] if m_sec2 else body).splitlines()
                     if re.match(r"^\s*-\s+\S", l)]
        if len(ents_body) >= 10:
            orphans = skim_orphans(items, ents_body)
            for idx, core, why in orphans[:5]:
                issues.append(("B", "速览",
                               f"6n 速览第{idx}条在正文找不到对应条目"
                               f"（{why}）：「{core[:40]}」——速览是正文的索引，"
                               f"指向空处等于替一条没写的新闻作证；"
                               f"须在正文补一条，或把该条从速览撤下"))
            if len(orphans) > 5:
                issues.append(("B", "速览",
                               f"6n 另有 {len(orphans) - 5} 条速览在正文无对应"))

    # ---------- 7. 链接数一致性 ----------
    urls = re.findall(r"\((https?://[^)\s]+)\)", body)
    uniq = set(u.rstrip("。，、") for u in urls)
    if claimed is not None and claimed != len(uniq):
        issues.append(("A", "文末", f"文末声明称 {claimed} 条唯一链接，实际 {len(uniq)} 条"))

    # ---------- 8. 禁用词 ----------
    for w in BANNED:
        if w in body:
            warns.append(("C", "用词", f"出现禁用词「{w}」{body.count(w)} 处"))

    # ---------- 8b. 行情接口当出处 ----------
    for u in sorted(uniq):
        if re.search(r"(push2|datacenter|api/qt|/api/|\.json\b|eastmoney\.com/api)", u):
            warns.append(("C", "来源", f"链接为行情接口而非新闻原文，宜换媒体页：{u[:70]}"))

    # ---------- 8b2. 正文编辑旁白（《好稿标准》第一原则） ----------
    # 这些是写给编辑自己看的话，读者不需要知道。可机检的部分：固定句式。
    NARRATION = [
        (r"本条按[^。]*收录", "本条按…收录"),
        (r"按通稿[^。]*顺序", "按通稿列名顺序"),
        (r"标题按[^。]*保留", "标题按…保留"),
        (r"未在稿件中给出", "未在稿件中给出"),
        (r"本条(?:为|属)[^。]*(?:级别|档)", "本条为X级"),
        (r"按(?:日期|时点)级收录", "按X级收录"),
        (r"口径(?:已|如下)[^。]*", "口径…"),
        (r"本节(?:仅|只)收录[^。]*", "本节仅收录…"),
        (r"(?:本次|本期)收录[^。]*剔除", "本期收录…剔除"),
    ]
    for pat, label in NARRATION:
        for m in re.finditer(pat, body):
            line_start = body.rfind("\n", 0, m.start()) + 1
            line_end = body.find("\n", m.end())
            line = body[line_start: line_end if line_end > 0 else len(body)]
            # 文末声明内的自述不算正文旁白
            if "本期严格执行" in line or "不构成投资建议" in line:
                continue
            warns.append(("B", "旁白", f"正文疑含编辑旁白「{label}」，删（《好稿标准》一）：…{m.group(0)[:40]}"))

    # ---------- 8b3. 铺陈型长句（《好稿标准》2.1） ----------
    # 只报"无并列标记 + 数字密度低 + 超长"的叙事堆砌；枚举型（数据罗列）与并列型（一是二是）不报。
    ENUM_MARK = re.compile(r"[一二三四五]是|首先|其次|再次|其一|其二|一方面|另一方面")
    for line in body.split("\n"):
        if not (line.startswith("- ") or re.match(r"^\d+\. ", line)):
            continue
        line_body = re.sub(r"（来源[^）]*）", "", line)
        for sent in re.split(r"[。！？]", line_body):
            clean = re.sub(r"^\s*[-*]\s+|^\s*\d+\.\s+", "", sent)
            clean = re.sub(r"[`\s]|\*\*|\[|\]|\(|\)", "", clean)
            n = len(clean)
            if n <= 100:
                continue
            if ENUM_MARK.search(clean):
                continue                      # 并列型（一是二是），合格
            if "；" in clean:
                continue                      # 分号分层，结构可辨，合格
            density = len(re.findall(r"\d", clean)) / max(n, 1)
            if density >= 0.12:
                continue                      # 枚举型，合格
            warns.append(("C", "长句",
                          f"{n} 字铺陈句（数字密度{density:.0%}、无并列标记），宜拆：{clean[:40]}…"))

    # ---------- 8c. 二至十节条数 ----------
    if len(present) >= 2:
        sec_counts = {}
        for i in range(1, len(present)):
            seg = body[present[i][1]: (present[i + 1][1] if i + 1 < len(present) else len(body))]
            sec_counts[present[i][0]] = len(re.findall(r"^\s*[-*]\s+", seg, flags=re.M))
        empty = [k for k, v in sec_counts.items() if v == 0]
        if empty:
            issues.append(("B", "结构", f"以下节无条目（可写\"当日无重大事项\"，不得空节）：{'、'.join(empty)}"))
        thin = [k for k, v in sec_counts.items() if v == 1]
        if thin:
            warns.append(("C", "结构", f"仅 1 条的节：{'、'.join(thin)}——不限条数，请确认非漏收"))

    # ---------- 8d. 关键指标数字一致性 ----------
    for iname, pat in NUM_ITEMS.items():
        vals = {}
        for mm in re.finditer(pat, body):
            v = _norm_num(mm.group(1))
            vals[v] = vals.get(v, 0) + 1
        if len(vals) > 1:
            detail = "／".join("%s（%d处）" % (k, c) for k, c in
                              sorted(vals.items(), key=lambda x: -x[1]))
            warns.append(("B", "数字", f"「{iname}」全文出现多个数值：{detail}"))

    # ---------- 8e. 正文日期—星期自洽 ----------
    if ty:
        for mm in re.finditer(r"(\d{1,2})月(\d{1,2})日[（(]\s*周([一二三四五六日天])\s*[）)]", body):
            mo, dd, wk = int(mm.group(1)), int(mm.group(2)), mm.group(3)
            wk = "日" if wk == "天" else wk
            year = ty if mo <= tmo else ty - 1
            try:
                wd3 = datetime.date(year, mo, dd).weekday()
            except ValueError:
                continue
            if WEEK_MAP[wd3] != wk:
                issues.append(("A", "日历",
                               f"正文「{mo}月{dd}日（周{wk}）」与实历不符，实为周{WEEK_MAP[wd3]}"))

    # ---------- 8f. 实施日起缺年份（《内容规范》2.4.1） ----------
    # 只查"日期＋起实施/施行/生效"这类**政策生效锚点**，不查普通新闻时点。
    # 普通时点省年份是常态（11月22日发布），但政策生效日跨月跨年，省年份易误读。
    for mm in re.finditer(r"(\d{1,2})月(\d{1,2})日\s*[起开]?\s*(?:起)?\s*(?:正式)?(?:实施|施行|生效|执行)", body):
        seg_start = max(0, mm.start() - 12)
        if re.search(r"20\d{2}\s*年\s*$", body[seg_start:mm.start()]):
            continue                      # 已写全年份
        if re.search(r"20\d{2}\s*年", body[seg_start:mm.start()]):
            continue
        warns.append(("B", "年份",
                      f"政策生效日「{mm.group(0)}」缺年份，正文须写全（《内容规范》2.4.1）："
                      f"…{body[max(0, mm.start() - 10):mm.end() + 4]}"))

    # ---------- 8g. 数字并列后「合计」（《好稿标准》4.1） ----------
    # 反模式：先摆分项再给合计。应改为先总数、再用"其中"拆解。
    # 关键：必须**验算**"分项之和 ≈ 合计值"才认定是该结构，否则句中的
    # "合计"与前面的数字没有加总关系（如"22家私募…合计持有5.24亿份"），
    # 只按字样匹配会大量误报。
    TOTAL_MARK = re.compile(r"(?:合计|共计|总计|累计)[^。，；]{0,6}?([近约逾超]?)\s*"
                            r"(\d[\d,\.]*)\s*(亿元|万亿|万元|亿份|万份|只|家)")
    UNIT_NUM = re.compile(r"([近约逾超]?)\s*(\d[\d,\.]*)\s*(亿元|万亿|万元|亿份|万份)")
    for line in body.split("\n"):
        if not (line.startswith("- ") or re.match(r"^\d+\. ", line)):
            continue
        line_body = re.sub(r"（来源[^）]*）", "", line)
        for sent in re.split(r"[。！？]", line_body):
            tm = TOTAL_MARK.search(sent)
            if not tm:
                continue
            try:
                total = float(tm.group(2).replace(",", ""))
            except ValueError:
                continue
            unit = tm.group(3)
            before = sent[:tm.start()]
            # 只取与合计同单位的分项，跨单位不可加
            parts = [float(v.replace(",", "")) for _q, v, u in UNIT_NUM.findall(before)
                     if u == unit]
            if len(parts) < 2:
                continue                      # 少于两个分项，不构成"分项+合计"
            s = sum(parts)
            if total <= 0:
                continue
            # 分项之和需与合计大致吻合（容忍四舍五入与"近/约"口径）
            if abs(s - total) / total > 0.15:
                continue                      # 加不起来，不是加总结构，跳过
            warns.append(("C", "数字",
                          f"分项在前、合计在后（{'＋'.join('%g' % p for p in parts[:4])}"
                          f"≈{total:g}{unit}），宜改为先总数后「其中」（《好稿标准》4.1）："
                          f"{re.sub(r'[*`]', '', sent)[:40]}…"))

    # ---------- 8h. 政策类条目缺信源交代（《好稿标准》3.1） ----------
    # 政策/监管条目应交代到"经X批准"或"发布《文件名》"层级。
    POLICY_KW = re.compile(r"(通知|方案|办法|细则|意见|规定|条例|指引|规划|公告)$|"
                           r"(通知|方案|办法|细则|意见|规定|条例|指引|规划|公告)」")
    for line in body.split("\n"):
        if not (line.startswith("- ") or re.match(r"^\d+\. ", line)):
            continue
        line_body = re.sub(r"（来源[^）]*）", "", line)
        head = re.match(r"^\s*[-*]\s+\*\*(.+?)\*\*", line_body)
        title = head.group(1) if head else ""
        # 判定为政策类：标题以文件类名词收尾，或正文含"印发/出台/发布通知"
        is_policy = bool(POLICY_KW.search(title)) or \
            bool(re.search(r"(印发|出台).{0,12}(通知|方案|意见|办法)|发布.{0,8}通知", line_body))
        if not is_policy:
            continue
        if re.search(r"经[^。，]{2,12}(批准|同意|审议通过)", line_body) or \
           re.search(r"《[^》]{4,60}》", line_body):
            continue                      # 有批准主体或文件名，达标
        warns.append(("C", "信源",
                      f"政策类条目缺信源交代（无「经X批准」也无《文件名》），"
                      f"建议补（《好稿标准》3.1）：{re.sub(r'[*`]', '', title)[:30]}"))

    # ---------- 8i. 观察段落缺落点（《好稿标准》5.1） ----------
    OBS_MARK = re.compile(r"\*\*(?:本报观察|机构观点)\*\*[：:]?")
    # 落点＝读者能据此判断"什么时候去看结果"。硬时点（今日/本周/月日）与
    # 相对时点（下一轮/下次会议/评议结论出具时/公布时）都算有效落点。
    # 只把"完全无时间参照"判为缺失，否则会误伤合规的相对时点表述。
    LANDING = re.compile(r"(今日|次日|首日|本周|下周|本月|月内|年内|"
                         r"下一?轮|下一?次|下一?期|"
                         r"出具|公布时|发布时|公布后|发布后|会议|评议|"
                         r"\d{1,2}月\d{1,2}日)")
    VAGUE = re.compile(r"(值得(?:持续)?关注|值得跟踪|影响深远|有待观察|尚待观察|拭目以待|"
                       r"后续效果值得)")
    for mm in OBS_MARK.finditer(body):
        tail = body[mm.end(): mm.end() + 260]
        tail = re.split(r"（来源|$", tail)[0]
        if not LANDING.search(tail):
            warns.append(("C", "观察",
                          f"观察段落无具体时点落点（《好稿标准》5.1）：{tail[:40]}…"))
        if VAGUE.search(tail):
            warns.append(("C", "观察",
                          f"观察段落含空泛收尾「{VAGUE.search(tail).group(0)}」，删（《好稿标准》5.1）"))

    # ---------- 8j. 社会新闻类个案（《章程》2.2.1） ----------
    # 判据落在**量刑动词**上，不落在"受贿罪""事故"这类名词上。
    # 理由：政策类稿件会合法出现名词（"明确受贿罪量刑标准""部署事故隐患排查"），
    # 但只有个案报道才出现"判处""宣判""获刑"这类量刑动作。按名词匹配会大量误报，
    # 按动作匹配才对应"主角是个人"这一实质（吸取病例007「关键词冒充结构判断」教训）。
    #
    # 适用范围与《章程》2.2.1 严格对齐：**国际新闻节不受本条限制**。地缘冲突必然
    # 伴随伤亡通报，若一并报会每期制造噪音，反而让规则失效。
    def _sec_of(pos):
        cur = ""
        for s, p in present:
            if p <= pos:
                cur = s
            else:
                break
        return cur

    CASE_HARD = [
        (r"一审(?:公开)?宣判", "一审宣判"),
        (r"一审被判", "一审被判"),
        (r"以受贿罪(?:判处|定罪|追究)", "以受贿罪判处"),
        (r"受贿[^。；]{0,20}?(?:判处|获刑)", "受贿量刑"),
        (r"判(?:处)?死缓", "判死缓"),
        (r"被判处(?:死刑|无期徒刑|有期徒刑)", "判处自由刑"),
        (r"获刑\s*\d+\s*年", "获刑"),
        (r"开除党籍(?:和|、)?(?:开除)?公职", "双开"),
    ]
    for pat, tag in CASE_HARD:
        for mm in re.finditer(pat, body):
            if _sec_of(mm.start()) == "国际新闻":
                continue
            ctx = body[max(0, mm.start() - 60): mm.end() + 40].replace("\n", " ")
            issues.append(("B", "题材",
                           f"疑似社会新闻类个案「{tag}」，本刊不采编（《章程》2.2.1）：…{ctx}…"))
    CASE_SOFT = [
        (r"(?:车祸|坠亡|溺亡|坍塌|火灾|爆炸)[^。；]{0,12}?造成", "事故个案"),
        (r"造成\s*\d+\s*人(?:死亡|受伤|遇难)", "伤亡通报"),
        (r"(?:离婚|出轨|绯闻|婚变|恋情)[^。；]{0,10}?(?:曝光|回应|争议)", "人物绯闻"),
    ]
    for pat, tag in CASE_SOFT:
        for mm in re.finditer(pat, body):
            if _sec_of(mm.start()) == "国际新闻":
                continue
            ctx = body[max(0, mm.start() - 60): mm.end() + 40].replace("\n", " ")
            if re.search(r"(?:应急管理部|国家防总|市场监管总局|水利部|气象局|卫健委)"
                         r"[^。；]{0,30}?(?:部署|印发|发布|启动|通知|响应)", ctx):
                continue          # 部委政策／应急响应属保留情形，不报
            warns.append(("C", "题材",
                          f"疑涉{tag}，请确认非个案报道（政策／应急响应可留）：…{ctx}…"))

    # ---------- 8k. 正文单条篇幅（《内容规范》1.6） ----------
    # 《内容规范》1.6 早在建制时就定了"正文章 30—120 字，深度条目可至 200 字"，
    # 但此前没有任何机检项执行它——结果为：11-23 晚报正文 40 条均 295 字、最长 505 字。
    # 规范不入机检＝没有规范。本项把它变成硬约束。
    #
    # 阈值分节（避免"一刀切逼编辑删信息"）：
    #   二至九节  上限 200 字 → 超则 B 级（正文条目应简明）
    #   十、特别关注 上限 250 字 → 该节须承载"本报观察＋时点落点"，
    #                              200 字装不下事实与判断两层，故单列放宽
    #   速览不在此项（已有 40—70 字专项）
    # 字数口径：剔除来源标注（含链接）与 Markdown 符号后的纯正文汉字数，
    # 与速览字数口径一致，避免"一样长两样算"。
    #
    # 存量豁免：本项 2026-11-23 起生效。此前已签发的期次按旧标准成稿，
    # 若一并追溯，六期历史稿会产出 40+ 条 B 级噪音，把真正的新问题淹没——
    # 而门禁的价值在于"当期的错看得见"，不是"历史的账算清楚"。
    # 故默认对 2026-11-23（含）之前的期次降为 C 级提示，仅作存量参考，不阻断签发。
    #
    # 但新规生效后成稿的当期必须严格适用，否则豁免会把当期一起放过。
    # 故加 --strict 开关：跳过存量豁免，全额执行。终检当期稿一律带 --strict。
    LIMIT_NORMAL, LIMIT_FOCUS = 200, 250
    legacy = bool(ty) and (ty, tmo, td) <= (2026, 11, 23) and not STRICT
    if len(present) >= 2:
        for i in range(1, len(present)):
            sec = present[i][0]
            cap = LIMIT_FOCUS if sec == "特别关注" else LIMIT_NORMAL
            seg = body[present[i][1]: (present[i + 1][1] if i + 1 < len(present) else len(body))]
            for mm in re.finditer(r"^\s*[-*]\s+(.+)$", seg, flags=re.M):
                it = mm.group(1)
                # 【口径统一 v2.8】2026-12-04 措施 36：改走 textmetric.plain_len()，
                # 与速览共用同一口径，消除"一样长两样算"。
                chars = plain_len(it)
                head = re.sub(r"\*\*|[*`]", "", it)[:22]
                if chars > cap:
                    if legacy:
                        warns.append(("C", "篇幅",
                                      f"「{sec}」单条 {chars} 字，超 {cap} 字新上限（存量稿，"
                                      f"仅提示不阻断）：{head}…"))
                    else:
                        issues.append(("B", "篇幅",
                                       f"「{sec}」单条 {chars} 字，超 {cap} 字上限"
                                       f"（《内容规范》1.6）：{head}…"))
                elif chars > cap * 0.9:
                    # 【告警降噪 v2.8】2026-12-04 措施 37。
                    # 原先 180—199 字（cap×0.9）全部报"接近上限，宜再删"。
                    # 实测后果有两层，都不好：
                    #   ①噪音：12-04 早报 41 条里 32 条落在此区间，单期 37 条告警。
                    #     告警量超过人能处理的量，等于没有告警——真正的超限反而被淹没。
                    #   ②反向塑造行为：被反复提醒"宜再删"，而 180—199 正是
                    #     "合规且信息足"的区间，删了就丢信息。于是编辑改到贴着上限写，
                    #     越写越厚。180—199 占比从 12-02 午报的 7% 涨到 12-04 早报的 78%，
                    #     中位数从 149 涨到 195。**机检在把稿子往上限推。**
                    # 故改为：只在"再不改就会超"的窄区间提示（cap−5 以上），
                    # 且全篇超 3 条时只汇总一行，不逐条刷屏。
                    if chars > cap - 5:
                        warns.append(("C", "篇幅",
                                      f"「{sec}」单条 {chars} 字，距 {cap} 字上限不足 5 字，"
                                      f"补稿时极易超限：{head}…"))

    # ---------- 8l. 同标题重复条目（改稿事故防线） ----------
    # 源自 2026-11-23 实战：一次整段替换把三条旧版重复粘贴进正文，财经新闻出现
    # 6 条重复。当时机检没有专门项，是靠"两条同标题都 256 字"的篇幅告警顺带暴露的——
    # 属于碰巧，不是防线。批量改写后重复粘贴是高频事故，须专设一项。
    #
    # 判据取"条目首句去标点后前 20 字"作指纹：标题改稿时首句通常保留，
    # 全文重复则指纹必撞。同节内撞即报 B 级（重复＝确定的多余内容，必须删）。
    if len(present) >= 2:
        for i in range(1, len(present)):
            sec = present[i][0]
            seg = body[present[i][1]: (present[i + 1][1] if i + 1 < len(present) else len(body))]
            seen_txt = {}
            for mm in re.finditer(r"^\s*[-*]\s+(.+)$", seg, flags=re.M):
                it = re.sub(r"\*\*|[*`]", "", mm.group(1)).strip()
                fp = re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", it)[:20]
                if len(fp) < 8:
                    continue
                if fp in seen_txt:
                    issues.append(("B", "重复",
                                   f"「{sec}」出现重复条目（首句指纹相同）：{it[:24]}…"))
                else:
                    seen_txt[fp] = it

    # ---------- 10. 窗口合规提示：来源时点早于刊期的可疑条目 ----------
    # 二手汇编（D 级）常把前几日旧闻混入当期。本项按"链接所在行的时点标注"
    # 与刊期比对，标出明显早于窗口的条目，供人工确认是否越窗。
    if ty:
        import datetime as _dt
        try:
            issue_day = _dt.date(ty, tmo, td)
        except ValueError:
            issue_day = None
        if issue_day:
            # 各刊窗口起点相对刊期的天数回退
            back = {"早": 1, "午": 0, "晚": 0}.get(kname, 1)
            stale = []
            for line in body.splitlines():
                scrubbed_pre = line
                # 关键前提（2026-11-23 修正）：窗口以"发布/见报时点"判定，不以正文提到的
                # 事件日期判定。《内容规范》2.1 明确"不以事件发生时间判定"。因此本项只在
                # 该行缺少来源时点标注时才检查正文日期；有落款时点则一律以落款为准。
                if re.search(r"（来源[：:][^）]*[｜|]\s*(?:时间|见报|发布|报道)[：:][^）]*）", line):
                    # 落款时点可解析时，用它本身判断是否越窗，而非正文日期
                    sm = re.search(r"[｜|]\s*(?:时间|见报|发布|报道)[：:]\s*(\d{1,2})月(\d{1,2})日", line)
                    if sm:
                        # 落款在窗口内，但若正文首日期与落款相差 >3 天，可能是"旧闻新发"
                        # （用新时点包装旧内容），仍提示人工确认，不静默放过。
                        # 区间/回顾/数据类表述不作为"旧闻新发"的证据（同前四类豁免）
                        if re.search(r"\d{1,2}月\d{1,2}日\s*[至\-—~]\s*\d{1,2}日", scrubbed_pre) \
                           or re.search(r"(上周|本周|周跌|周涨|回顾|全周|当周|截至|截止)", scrubbed_pre) \
                           or re.search(r"(伦敦金|COMEX|报[\d\.]+美元|收盘|开盘|盘中)", scrubbed_pre):
                            continue
                        # 先剔除含年份的日期（"2026年1月1日至12月31日"里的 1月1日 不是旧闻）
                        pre_scrub = re.sub(r"20\d{2}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日", " ", scrubbed_pre)
                        # 再剔除"X年1月1日至12月31日"这类完整年度区间的后半段
                        pre_scrub = re.sub(r"\d{1,2}\s*月\s*\d{1,2}\s*日\s*[至\-—~]\s*\d{1,2}\s*月\s*\d{1,2}\s*日",
                                           " ", pre_scrub)
                        fm = re.search(r"(\d{1,2})月(\d{1,2})日", pre_scrub)
                        if fm:
                            try:
                                fd = _dt.date(issue_day.year, int(fm.group(1)), int(fm.group(2)))
                                sd = _dt.date(issue_day.year, int(sm.group(1)), int(sm.group(2)))
                                if (sd - fd).days > 3:
                                    stale.append((-(sd - fd).days,
                                                  "[旧闻新发?] " + line.strip()[:60]))
                            except ValueError:
                                pass
                        continue
                # 先剔除带年份的日期（如"2027年1月1日"），它们不是待比对的刊期邻近时点，
                # 否则"1月1日"会被误判为去年而发生 300 多天的假报警。
                scrubbed = re.sub(r"20\d{2}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日", " ", line)
                mm = re.search(r"(\d{1,2})月(\d{1,2})日", scrubbed)
                if not mm:
                    continue
                mo2, d2 = int(mm.group(1)), int(mm.group(2))
                try:
                    dt2 = _dt.date(issue_day.year, mo2, d2)
                except ValueError:
                    continue
                # 未来日期（预告、将实施、复牌等）不是旧闻，直接跳过；
                # 只有明显早于刊期才可能是二手汇编带入的旧闻。
                # 跨年仅在"未来超过 60 天"时才按上一年解释（如 1 月稿中提 11 月）。
                if dt2 > issue_day:
                    if (dt2 - issue_day).days > 60:
                        dt2 = _dt.date(issue_day.year - 1, mo2, d2)
                    else:
                        continue
                # 回看型表述（"今年3月20日以来""10月15日以来"）是统计基准点，
                # 不是本条新闻的发生时点，跳过，否则会产生几十天的假报警。
                if re.search(r"(\d{1,2})月(\d{1,2})日\s*(以来|至今|起)", scrubbed):
                    continue
                # 区间/回顾型（2026-11-23 补充）：以下四类日期是"统计区间"或"回顾口径"，
                # 不是本条新闻的发布时点，比刊期早属正常，跳过。
                # ①区间："11月18日至20日""11月16日—20日"
                if re.search(r"\d{1,2}月\d{1,2}日\s*[至\-—~]\s*\d{1,2}日", scrubbed):
                    continue
                # ②数据截至/统计口径："截至11月20日""11月20日数据"（周末无数据，必然回溯）
                if re.search(r"(截至|截止|数据\s*(?:截|所)?至?)\s*\d{1,2}月\d{1,2}日", scrubbed):
                    continue
                # ③周度回顾："上周""本周""周度""回顾"等口径词
                if re.search(r"(上周|本周|周跌|周涨|周报|回顾|全周|当周)", scrubbed):
                    continue
                # ④星期标注的周末数据（周六周日无交易，引用周五数据属正常）
                if re.search(r"\d{1,2}月\d{1,2}日[（(]周[六日][）)]", scrubbed):
                    continue
                gap = (issue_day - dt2).days
                if gap > back + 2:   # 给 2 天容差（背景数据、累计口径等）
                    stale.append((gap, line.strip()[:60]))
            if stale:
                stale.sort(reverse=True)
                top = stale[:5]
                warns.append(("B", "窗口",
                              f"有 {len(stale)} 处正文时点早于刊期 3 天以上，"
                              f"可能为二手汇编带入的窗口外旧闻，须逐条确认："))
                for gap, txt in top:
                    warns.append(("B", "窗口", f"  早 {gap} 天：{txt}"))

    # ---------- 9. 传闻栏警示 ----------
    if "市场传闻" in dict(present):
        pos = dict(present)["市场传闻"]
        if "请勿据此决策" not in body[pos:pos + 2500]:
            warns.append(("B", "传闻", "市场传闻节缺「请勿据此决策」警示"))

    # ---------- 8m. 跨刊整段搬运（《章程》2.1，2026-11-25） ----------
    # 重复采编是允许的（读者不保证连读三刊），但"一字不改地搬运"不允许。
    # 只提示不阻断：是否构成搬运须人判断。
    for w in check_cross_dup(path):
        warns.append(w)

    return {
        "name": name, "path": path, "issues": issues, "warns": warns,
        "stats": {"节": len(present), "速览条数": len(items),
                  "来源标注": src_n, "链接": link_n, "唯一链接": len(uniq),
                  "字数": len(re.sub(r"\s", "", body))},
    }


# ==================== 链接验活 ====================
BAD_TITLE = re.compile(
    r"(页面找不到了|页面不存在|页面已删除|已下架|您访问的页面|访问的页面找不|"
    r"Not\s*Found|404\s*[您你]|错误页面|出错啦|内容不存在|文章不存在|"
    r"该内容已被发布者删除|此内容因违规无法查看|参数错误)", re.I)

# 反爬／人机验证／JS 挑战页特征：这类页面「取不到正文」不等于「链接失效」，
# 必须与假活链严格区分，否则会误判为 A 级并导致编辑误删有效来源。
WAF_MARK = re.compile(
    r"(aliyun_waf|aliyunwaf_|acw_sc__v2|renderData\"|seccaptcha|captchaPage|"
    r"rightValidate|haplat\.net|sbu_iframe_resizer|_bot_sbu|"
    r"环境异常|完成验证后即可继续访问|人机验证|安全验证|滑动验证|"
    r"cf-browser-verification|challenge-platform|__jsluid|"
    r"Checking your browser|Just a moment)", re.I)

# 需要走「协议升级重试」的站：http 会被 403，https 正常
HTTPS_PREFER = ("eastmoney.com", "10jqka.com.cn", "sina.com.cn", "eastmoney.com")


def _ua():
    return ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


# 【2026-12-05 措施 49】反爬空壳页阈值。
# 实测 4 个域名首页 200 但仅 237—4332 字节；正文页均 >1 万字节。
# 取 3000 字节：既能拦住空壳，又不会误伤短小的真实页面。
EMPTY_PAGE_BYTES = 3000


def link_alive(url, timeout=12):
    code, note = _link_urllib(url, timeout)
    if code == 200 and "空壳页" not in note:
        return code, note
    # 200 但疑似反爬空壳页 → 用 curl 复核一次，不直接判活
    c2, _n2 = _link_curl(url, timeout)
    if c2 == 200 and "空壳页" not in note:
        return 200, "curl复核通过"
    if code == 200:
        # urllib 与 curl 都是 200，但正文过短：如实报告，不当作正常活链
        return 200, note
    # http 403/000 时尝试升级协议：不少站点只拦 http 明文
    if code in (403, 0, 301, 302) and url.startswith("http://"):
        c3, n3 = _link_curl("https://" + url[7:], timeout)
        if c3 == 200:
            return 200, "https升级后通过（建议改用https）"
    # 302 交给 urllib 自动跟随后再判一次（curl 未加 -L 时会把 302 当失败）
    if code in (301, 302, 303, 307):
        c4, n4 = _link_curl_follow(url, timeout)
        if c4 == 200:
            return 200, "跟随重定向后通过（建议直接使用终址）"
        if c4 in (401, 403):
            return c4, "重定向至鉴权/反爬页"
    return code, note


def _link_curl_follow(url, timeout=15):
    import subprocess
    try:
        out = subprocess.run(
            ["curl", "-s", "-o", os.devnull, "-L", "-w", "%{http_code}",
             "-A", _ua(), "--compressed", "--max-time", str(timeout),
             "-H", "Accept-Language: zh-CN,zh;q=0.9", url],
            capture_output=True, text=True, timeout=timeout + 5)
        return int((out.stdout or "0").strip() or 0), ""
    except Exception as e:
        return 0, type(e).__name__


def _link_urllib(url, timeout):
    import urllib.request
    import urllib.error
    req = urllib.request.Request(url, method="GET", headers={
        "User-Agent": _ua(),
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            # 【2026-12-05 措施 49】必须读 body 判空壳。
            # 原实现只看 status，200 就判"活"。但实测有反爬空壳页：
            #   paper.people.com.cn 267B、bse.cn 345B、
            #   nfra.gov.cn 237B、wallstreetcn.com 4332B
            # ——首页返回 200 但几乎无内容，正文页均正常。
            # 若验活只查首页（或链接恰好指向首页），会把活源误判成失效。
            body = r.read(200000)
            if len(body) < EMPTY_PAGE_BYTES:
                return r.status, "疑似反爬空壳页（仅 %d 字节）" % len(body)
            return r.status, ""
    except urllib.error.HTTPError as e:
        return e.code, str(e.reason)[:60]
    except Exception as e:
        return 0, type(e).__name__ + ":" + str(e)[:50]


def _link_curl(url, timeout=15):
    import subprocess
    try:
        out = subprocess.run(
            ["curl", "-s", "-o", os.devnull, "-w", "%{http_code}",
             "-A", _ua(), "--compressed", "--max-time", str(timeout),
             "-H", "Accept-Language: zh-CN,zh;q=0.9", url],
            capture_output=True, text=True, timeout=timeout + 5)
        return int((out.stdout or "0").strip() or 0), ""
    except Exception as e:
        return 0, type(e).__name__


def fetch_title(url, timeout=18):
    """抓标题。返回 (标题, 说明, 判定)。

    判定取值：
      ok      标题正常，可确认内容
      error   标题命中错误页特征 → 假活链（A 级）
      waf     反爬验证页／JS 挑战页 → 需人工复核，不判 A
      empty   响应体为空
      notitle 无 title（多为纯 JS 渲染页，如客户端 H5）→ 需人工复核
    """
    import subprocess
    try:
        out = subprocess.run(
            ["curl", "-s", "-L", "-A", _ua(), "--compressed",
             "--max-time", str(timeout),
             "-H", "Accept-Language: zh-CN,zh;q=0.9", url],
            capture_output=True, timeout=timeout + 6)
        raw = out.stdout or b""
    except Exception:
        return None, "取文失败", "empty"
    # 空体多为协议被拦：升级 https 再取一次
    if not raw and url.startswith("http://"):
        try:
            out = subprocess.run(
                ["curl", "-s", "-L", "-A", _ua(), "--compressed",
                 "--max-time", str(timeout),
                 "-H", "Accept-Language: zh-CN,zh;q=0.9",
                 "https://" + url[7:]], capture_output=True, timeout=timeout + 6)
            raw = out.stdout or b""
        except Exception:
            pass
    if not raw:
        return None, "响应体为空（含https重试），需人工复核", "empty"

    txt = None
    for enc in ("utf-8", "gb18030"):
        try:
            cand = raw.decode(enc)
            if cand.count("\ufffd") <= 3:
                txt = cand
                break
        except UnicodeDecodeError:
            continue
    if txt is None:
        txt = raw.decode("utf-8", "ignore")

    # 微信公众号：标题在 msg_title 变量里，<title> 常为空
    m = re.search(r"var\s+msg_title\s*=\s*'([^']*)'", txt)
    if not m:
        m = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']*)', txt, re.I)

    if not m:
        m = re.search(r"<title[^>]*>(.*?)</title>", txt, re.S | re.I)

    if WAF_MARK.search(txt) and not (m and m.group(1).strip()):
        return None, "反爬验证页（非失效，需人工开浏览器复核）", "waf"

    if not m:
        if WAF_MARK.search(txt):
            return None, "反爬验证页（非失效，需人工开浏览器复核）", "waf"
        return "", "无 title（多为JS渲染页），需人工复核", "notitle"

    title = re.sub(r"\s+", " ", m.group(1)).strip()
    if not title:
        if WAF_MARK.search(txt):
            return None, "反爬验证页（非失效，需人工开浏览器复核）", "waf"
        return "", "title为空（多为JS渲染页），需人工复核", "notitle"
    if BAD_TITLE.search(title):
        return title, "页面实为错误页", "error"
    # 措施 44：顺带提取真实作者。页面已在此处抓下，提取不额外发请求。
    # 用途：识别「标注名只写平台、真实作者是别家媒体」的转载冒充。
    # 【2026-12-04 实测】两路信号，缺一不可：
    #   ① author.@type.name —— 转载页有（如「央视财经」「证券日报」）；
    #   ② 自采页**没有** author 字段，但页面 names 里出现腾讯系账号
    #      （「新闻妹」「财经助手」）——只查 author 会把 13 条自采全部误判为转载。
    a = re.search(
        r'"author"\s*:\s*\{"@type"\s*:\s*"[^"]*"\s*,\s*"name"\s*:\s*"([^"]{1,40})"',
        txt)
    if a:
        _page_authors[url] = a.group(1).strip()
    else:
        names = set(re.findall(r'"name"\s*:\s*"([^"]{2,24})"', txt))
        own = names & TENCENT_OWN_ACCOUNTS
        if own:
            _page_authors[url] = sorted(own)[0]
    return title, "", "ok"


def item_fingerprints(path, n=None):
    """抽取一篇成稿的全部正文条目正文（归一化文本），供跨刊比对。

    返回 [(归一化全文, 原文前40字)]。归一化＝去掉 Markdown 符号与全部非文字字符。
    """
    try:
        with open(path, encoding="utf-8") as f:
            t = f.read()
    except OSError:
        return []
    secs = list(re.finditer(r"^##\s*[一二三四五六七八九十]、", t, re.M))
    out = []
    for i, m in enumerate(secs):
        if i == 0:          # 跳过速览节：速览是索引，与正文重复属正常
            continue
        e = secs[i + 1].start() if i + 1 < len(secs) else len(t)
        seg = t[m.start():e]
        for mm in re.finditer(r"^-\s+(.+?)(?=^-\s|\Z)", seg, flags=re.M | re.S):
            raw = mm.group(1)
            s = re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]", "", raw)
            if len(s) < 25:
                continue
            out.append((s, re.sub(r"\s+", " ", raw).strip()[:44]))
    return out


# 跨刊相似度阈值（2026-11-25 实测标定）
# 取 0.80：实测同日／相邻刊的真实条目对中，「正常重述」最高 64%，
# 而「核心事实段一字未改、仅补尾巴」的那一条为 81%。0.80 可分开两者。
CROSS_DUP_RATIO = 0.80


def check_cross_dup(path):
    """8m 跨刊整段搬运：与同日／前一日其他刊比对，报高度雷同的条目。

    《章程》2.1（2026-11-25）允许后刊重复采编重叠期重大新闻，但禁止"一字不改地搬运"。
    判据不是"前 N 字相同"——同一事件的正常重述往往开头也相同（事件主体一样）。
    改用整体序列相似度：≥0.80 视为搬运嫌疑，须改写为重述。
    只提示不阻断：是否构成搬运须人判断。
    """
    base = os.path.basename(path)
    m = re.match(r"新闻(早|午|晚)报_(\d{4}-\d{2}-\d{2})", base)
    if not m:
        return []
    d = datetime.date.fromisoformat(m.group(2))
    mine = item_fingerprints(path)
    if not mine:
        return []
    warns = []
    # 比对范围：同日三刊 + 前一日晚报（早报窗口与前一晚报重叠 3 小时）
    cands = []
    for delta, kinds in ((0, "早午晚"), (-1, "晚")):
        day = d + datetime.timedelta(days=delta)
        for k in kinds:
            fn = os.path.join(BASE, "05_归档", day.strftime("%Y-%m"),
                              f"新闻{k}报_{day}.md")
            if os.path.isfile(fn) and os.path.abspath(fn) != os.path.abspath(path):
                cands.append((f"{day} {k}报", fn))
    for label, fn in cands:
        other = item_fingerprints(fn)
        if not other:
            continue
        for mytxt, myhead in mine:
            best, bestop = 0.0, None
            for otxt, ohead in other:
                # 长度悬殊的直接跳过（避免短句被长文吞掉误判）
                if min(len(mytxt), len(otxt)) / max(len(mytxt), len(otxt)) < 0.5:
                    continue
                r = difflib.SequenceMatcher(None, mytxt, otxt).ratio()
                if r > best:
                    best, bestop = r, ohead
            if best >= CROSS_DUP_RATIO:
                warns.append(("B", "重复",
                              f"与 {label} 相似度 {best*100:.0f}%，疑整段搬运"
                              f"（重复采编须重写措辞、补增量）：{myhead}"))
    return warns


def verify_links(path, limit=None, titles=True):
    with open(path, encoding="utf-8") as f:
        body = strip_code(f.read())
    urls, seen = [], set()
    for u in re.findall(r"\((https?://[^)\s]+)\)", body):
        u = u.rstrip("。，、；")
        if u not in seen:
            seen.add(u)
            urls.append(u)
    if not urls:
        print("  ⛔ 未解析到任何链接，验活中止（防止假阴性）")
        return {"n": 0, "ok": 0, "fails": [], "bad": [], "manual": [], "upgraded": []}
    if limit:
        urls = urls[:limit]
    fails, bad_title, manual, upgraded, ok = [], [], [], [], 0
    for i, u in enumerate(urls, 1):
        code, note = link_alive(u)
        if "https升级" in (note or ""):
            upgraded.append((u, note))
        if code == 200:
            ok += 1
            if titles:
                t, err, kind = fetch_title(u)
                if kind == "ok" and t:
                    _agg_titles[u] = t
                if kind == "error":
                    bad_title.append((u, t[:44]))
                elif kind in ("waf", "notitle", "empty"):
                    manual.append((u, err))
        else:
            fails.append((u, code, note))
        if i % 10 == 0:
            print(f"  …已验 {i}/{len(urls)}", flush=True)
    return {"n": len(urls), "ok": ok, "fails": fails,
            "bad": bad_title, "manual": manual, "upgraded": upgraded}


def fix_link_count(path):
    """措施 18（2026-11-28）：文末「N条唯一链接」禁手填，一律脚本回写。

    背景：同一处连错 5 次——11-25 占位符、11-26 早报 25→30、11-26 午报 42→52、
    11-27 早报 26→27、11-28 早报 18→14。日复盘卡三次写"改回写"却始终未落地。
    核心认知：手填的数字必然错，因为条目是边写边删的，人记不住最终唯一链接数。

    返回 (旧值, 新值, 是否改写)。无文末声明或无该句式时返回 (None, None, False)。
    """
    try:
        raw = open(path, encoding="utf-8").read()
    except OSError:
        return None, None, False
    # 2026-11-28 二次修正：原正则只认纯数字，写 "N条唯一链接" 占位符时静默不改，
    # 导致同一处连续第 6 次出错（午报 A 级复发）。现允许占位符 N/n/Ｘ，一律覆盖。
    m = re.search(r"(本期严格执行.*?)(\d+|[NnＮ]|Ｘ|X)(\s*条唯一链接)", raw, flags=re.S)
    if not m:
        return None, None, False
    # 2026-11-28 三次修正：正文用 <> 或裸 URL 标注时，原正则会算得 0 条并
    # 把"18 条"改写成"0 条"——回写工具反过来毁掉正确数字。两条守卫：
    #   ①同时认 (URL)、<URL>、以及正文里的裸 URL 三种写法；
    #   ②若全篇链接数为 0，一律不改写（0 条真实链接由 6 项 A 级报出，
    #     不该由这里静默"修"成一个更错的数字）。
    urls = re.findall(r"(?:\((https?://[^)\s]+)\)|<(https?://[^>\s]+)>|(?<![(\[<])(https?://[^\s)\]>，。、]+))", raw)
    urls = [next(x for x in t if x) for t in urls if any(t)]
    uniq = set(u.rstrip("。，、") for u in urls)
    old = int(m.group(2)) if m.group(2).isdigit() else -1
    new = len(uniq)
    if new == 0:
        return old, 0, False
    if old == new:
        return old, new, False
    fixed = raw[:m.start(2)] + str(new) + raw[m.end(2):]
    open(path, "w", encoding="utf-8").write(fixed)
    return old, new, True


def _judge_ontime(finish_hhmm, deadline_hhmm, same_day=True):
    """准时判定的单一实现。返回 (应记值 or None, 说明)。

    None 表示"不判"——早发不并入准时率（见 check_on_time_ledger 说明）。
    拆成纯函数是为了能用边界样本测：判定逻辑一改，样本立刻能证伪。

    【2026-12-02 措施 34】改了「大迟到」的处置。
        旧版 `if lt < -180 or lt > 180: 不判`，用同一个 180 分钟闸门
        同时挡「跨日/录错」和「迟到三小时以上」。12-02 午报 19:40 才推
        （晚 430 分钟，读者迟 7 小时 10 分收到），落在闸门之外 → 判 None
        → `--ontime` 一句话不说，复盘卡写「1/1 准时」也没人拦。
        **最严重的迟到被静默豁免，而这道闸门原本是为了防误判。**
        现在拆开：负方向（早发超 3 小时）仍不判——那只能是跨日或录错；
        正方向（迟到超 3 小时）判 0，因为「迟到三小时以上」怎么算都是迟，
        把方向搞反并不会让它变成准时。跨日的真正判据交给 same_day。
    """
    try:
        # 【措施 58】按秒算差值。旧版只读 hh:mm，「晚 10 分 1 秒」被判成
        # 「晚 10 分」——正好落在 10 分钟硬线内侧，迟了一秒却报准时。
        # 写端 publish.check_early 一直按秒判，读端却按分钟判，两端不同精度
        # 正是本措施的靶子；55 期实测改后零期翻转，历史结论不受影响。
        _fh = int(finish_hhmm[:2])
        _fm = int(finish_hhmm[3:5])
        _fs = (int(finish_hhmm[6:8])
               if len(finish_hhmm) >= 8 and finish_hhmm[5:6] == ":" else 0)
        lt = ((_fh * 60 + _fm + _fs / 60)
              - (int(deadline_hhmm[:2]) * 60 + int(deadline_hhmm[3:5])))
    except Exception:
        return None, "时刻无法解析，跳过"
    # 第 17 组边界样本抓出的洞：finish 00:10 对硬线 23:59，裸减法得
    # -1429 分钟，被归成"早发 23 小时"——跨日被当成了早发。
    # 【措施 34 顺序修正】same_day 判定必须排在算术闸门之前。
    #   次日 09:00 补发前一日 21:00 的晚报，裸减法得 -720 分钟，
    #   若先过闸门就会被当作"录错"跳过——而这正是最该报迟的形态。
    #   跨日与否是文件里读出来的事实，比时刻算术可靠，优先级更高。
    if not same_day:
        # 日志日期与刊期日期不同 = 隔日才发。无论几点都是迟，不可能是准时。
        return 0, f"隔日发布（日志日期与刊期不符），按迟计"
    # 负方向超 180 分钟只能是跨日或录错，一律不判，宁可留空也不给错数。
    # 【措施 58】lt 现为浮点分钟，提示文案保留秒：整数分只印分，带小数印到秒，
    # 否则「晚 10 分 1 秒」会印成「晚 10.016666666666666 分钟」。
    def _fmt(x):
        if abs(x - round(x)) < 1 / 120:          # 差距不到半秒，按整分说
            return f"{round(x)} 分钟"
        return f"{int(x)} 分 {abs(x - int(x)) * 60:.0f} 秒"
    if lt < -180:
        return None, f"与硬线相差 {_fmt(lt)}，疑跨日或时刻录错，不判"
    if lt < -10:
        return None, f"早发 {_fmt(-lt)}，属纪律项，不计入准时率"
    if lt <= 10:
        return 1, f"晚 {_fmt(lt)}，在 10 分钟硬线内"
    if lt > 180:
        return 0, f"晚 {_fmt(lt)}（超 3 小时，仍计为迟，不再豁免）"
    return 0, f"晚 {_fmt(lt)}，超 10 分钟硬线"


def check_on_time_ledger():
    """指标表「准时发布率」与 publish_timing.log 对账（措施 26，2026-11-29）。

    为什么要有这一项：
        11-29 早报 08:17:30 才 finish（晚 17 分钟，daybrief 判 ⚠），
        指标表却记「1/1（08:00:05 准点 --finish…迟 17 分 26 秒）」——
        同一格里"准点"与"迟 17 分"并存，且**已计入累计准时率 9/21**。
        11-26 早报反向：卡里记 0/1，日志 finish 08:09（晚 9 分钟，在硬线内）。
        四个错项方向相反，说明不是"偏松"或"偏严"，而是**口径从未统一**：
        一会儿按站点 finish 算，一会儿按微信送达算，一会儿把早发也算成不准时。

    判定口径（本节唯一口径，依据《SOP》1.0「指定时刻后 10 分钟内完成」）：
        · 取当日 publish_timing.log 最后一笔 action=finish 的时刻
        · 晚 ≤10 分钟 → 准时（1）；晚 >10 分钟 → 迟（0）
        · 早发（<-10）→ 不判，属「不早发」纪律项，另记

    只读不写。返回问题列表；空列表表示对账通过。
    """
    import glob as _glob
    cards = sorted(_glob.glob(os.path.join(BASE, "07_临时", "日复盘卡_*.md")))
    if not cards:
        return []
    log = os.path.join(BASE, "07_临时", "publish_timing.log")
    if not os.path.isfile(log):
        return []

    DEAD = {"早报": "08:00", "午报": "12:30", "晚报": "21:00"}
    # 【措施 34】同一 (日期,刊别) 可能有多笔 finish（正常发布＋补编重推），
    # 旧版用 dict 直接赋值，后一笔把前一笔覆盖掉——只能比较"最后一笔"，
    # 而指标表主行记的是"首次发布"。故改为按序存全部。
    fin = {}
    fail = {}   # 【措施 53】finish-FAILED：推了没送达，判 0 而不是"没看成"
    for line in open(log, encoding="utf-8", errors="replace"):
        p = line.rstrip("\n").split("\t")
        # 【2026-11-30 措施 31】只认 finish。publish.py 的 --dry-run 曾把验证动作
        # 也写成 finish，日志里与真实发布无法区分，本表据此判"晚 35 分钟"——
        # 一个由验证本身制造出来的假事实。dry 已改记 finish-DRY，这里显式排除。
        if len(p) < 3 or p[2] != "finish":
            # 【措施 53】推送失败也要收：12-06 晚报两笔 finish-FAILED、
            # 读者零收到，指标表记 0/1 是**对的**。旧版只认成功 finish，
            # 于是这一行落进「未能判定·日志无该期 finish」——把一个
            # 可判且已判对的行，报成了"没看成"。判据就在日志里，
            # 缺的不是数据，是读数端不认这个状态词（与措施 35 同源）。
            if len(p) >= 3 and p[2] == "finish-FAILED":
                mf = re.search(r"新闻(早|午|晚)报_(\d{4}-\d{2}-\d{2})", p[1])
                if mf:
                    fail.setdefault((mf.group(2), mf.group(1) + "报"), []).append(
                        (p[0][11:16], p[0][:10]))
            continue
        m = re.search(r"新闻(早|午|晚)报_(\d{4}-\d{2}-\d{2})", p[1])
        if m:
            # 同时存日志日期：跨日补发与当日迟到必须分开判。
            fin.setdefault((m.group(2), m.group(1) + "报"), []).append(
                # 【措施 58】存满 hh:mm:ss。旧版截成 hh:mm，把「晚 10 分 1 秒」
                # 读成「晚 10 分」，硬线边界判反（test_sec58 D3 抓出）。
                # 55 期实测：改秒级后零期翻转，属纯精度修正、不改历史结论。
                (p[0][11:19], p[0][:10]))

    probs = []
    skipped = []          # 见到行却没判的行：必须报出来，不能静默略过
    for card in cards:
        text = open(card, encoding="utf-8").read()
        # 【措施 34 第三处】只看「一、本期三个观察指标」这一节。
        # 旧版扫全文所有 `| 2026-` 开头的行，把「二、三问记录」的六列表
        # （日期｜刊次｜最费时…）也当指标表读，41 行报「列数≠4」。
        # 噪声会淹没真问题——上一版正是靠"少看几行"把真问题藏了起来，
        # 这一版反过来，先把看的范围划清，再要求范围内一行不许漏。
        sec = re.search(r"##\s*一、[^\n]*\n(.*?)(?=\n##\s)", text, flags=re.S)
        if not sec:
            continue
        for line in sec.group(1).splitlines():
            # 指标表是四列：期次｜准时发布率｜复盘留痕率｜A 级差错
            if not line.startswith("| 2026-"):
                continue
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) != 4:
                skipped.append((cols[0][:22], f"列数 {len(cols)}≠4"))
                continue
            km = re.search(r"(早|午|晚)报", cols[0])
            if not km:
                continue
            day_c = cols[0][:10]
            kind = km.group(1) + "报"
            # 【措施 34 第二处】原正则 `^(\d+)/` 匹配不到 `**0/1**`——
            # 而卡里恰恰把「迟到待更正」的行加粗强调。于是整行被 continue
            # 静默跳过，`--ontime` 报「3 处不一致」，实际最少 7 处。
            # **越是想引人注意的行，越被格式挡在检查之外。**
            # 与留痕单 4.1「**39** 导致正则解析失败」是同一个病：
            # 人用 Markdown 强调数字，机器只认裸字符。
            claim_m = re.match(r"(?:\*{1,2})?\s*(\d+)\s*/\s*(\d+)", cols[1])
            if not claim_m:
                skipped.append((cols[0][:22], "准时率首列非「N/M」"))
                continue
            # 【措施 34 第四处】补编／重编行与主行共用 (日期,刊别)，
            # 一笔 finish 无法区分对应哪一行。硬配就会把主行的准时
            # 拿去比补编行的时刻，凭空造出一处"不一致"。宁可不判。
            if re.search(r"补编|重编|重发", cols[0]):
                skipped.append((cols[0][:22], "补编行无独立 finish 可对，不判"))
                continue
            fl = fin.get((day_c, kind))
            if not fl:
                # 【措施 53】有 finish-FAILED 而无成功 finish：确切的"迟到"，
                # 不是"没看成"。读者在准点时刻一条没收到，指标表就该是 0/1。
                ff = fail.get((day_c, kind))
                if ff:
                    claim = int(claim_m.group(1))
                    if claim != 0:
                        probs.append({
                            "日期": day_c, "刊": kind, "卡记": f"{claim}/1",
                            "日志finish": ff[-1][0] + "(推送失败)", "应为": "0/1",
                            "理由": f"两次推送均失败，读者零收到，准时率应为 0",
                        })
                    continue
                skipped.append((cols[0][:22], "发布日志无该期 finish"))
                continue
            claim = int(claim_m.group(1))
            # 【措施 34 第四处（修正版）】同一 (日期,刊别) 可能有多笔 finish：
            # 正常发布一笔 + 补编重推一笔；也可能先误发再补发（11-26 晚报
            # 20:30 与 20:58 两笔）。**哪一笔对应指标表哪一行，从数据里读不出来。**
            # 硬取「第一笔」会把 11-26 晚报的真不一致（卡记 0/1，末笔 20:58
            # 实为准时）静默吞掉；硬取「最后一笔」会把 12-02 晚报的正常行
            # 拿补编的 21:24 去比，凭空造一处不一致。
            # 故：只要有任何一笔与卡记吻合即视为一致；全不吻合才报，
            # 报时用末笔（措施 26 原口径）作说明。既不吞真问题，也不造假的。
            judged = []
            for hhmm, fday in fl:
                v, w = _judge_ontime(hhmm, DEAD[kind], same_day=(fday == day_c))
                judged.append((hhmm, v, w))
            if any(v == claim for _, v, _ in judged):
                continue
            f_hhmm, actual, why = judged[-1]
            if actual is None:
                continue          # 早发/解析失败，不属本项
            if claim != actual:
                probs.append({
                    "日期": day_c, "刊": kind, "卡记": f"{claim}/1",
                    "日志finish": f_hhmm, "应为": f"{actual}/1", "理由": why,
                })
    check_on_time_ledger.skipped = skipped
    return probs


# 日复盘卡制度的生效日（`日复盘卡_2026-12.md` 头部自述「本卡自 2026-12-01 起新建」）。
# 早于此日的期次缺行属历史遗留，列出但不计入当次失败——否则 `--ontime` 会长期
# 挂一条永远改不动的红项，红项一旦「改不动」就会被习惯性忽略，比不报更坏。
CARD_EPOCH = "2026-12-01"


def check_sum_rows(path=None):
    """指标表「累计行」与逐行明细对账（措施 51，2026-12-05）。

    为什么要有这一项（措施 49 之后暴露的第三层）：
        12-05 的卡里手写累计是「3/16」。把同表里的行逐行相加，实为 8/21。
        这个 3/16 自 12-04 起被反复引用，写进了三份全天总结、写进了复盘卡的
        更正说明，却**从未与它自己的明细行对过账**。前面两层的病是：
            49 → 该有的行没进检查范围（缺行）
            51 → 别处的行被当成这里的行（混表）
        本条是第三层：**汇总数与明细互不校验**。三层合起来才是同一个病的全貌——
        让缺看起来像不缺，让错看起来像对得上。

        机检天然能做这件事：明细全在同一张表里，求和不需要任何外部事实。

    判据：
        · 明细 = 指标表内所有首列可识别刊别的行，抽出「N/M」的左值求和、右值求和
        · 累计行 = 首列含「累计」的行，抽第一个「N/M」
        · 两种口径都算：全部行（含补编）与主行（剔补编／重编），任一吻合即通过。
          因为补编行是否独立计属人为约定，不强加，但**必须至少有一种口径能对上**。

    返回问题列表；空列表表示对账通过。
    """
    import glob as _glob
    card = path or sorted(_glob.glob(os.path.join(BASE, "07_临时", "日复盘卡_*.md")))[-1] \
        if _glob.glob(os.path.join(BASE, "07_临时", "日复盘卡_*.md")) else None
    if not card or not os.path.isfile(card):
        return []
    t = open(card, encoding="utf-8").read()
    sec = re.search(r"##\s*一、[^\n]*\n(.*?)(?=\n##\s)", t, flags=re.S)
    if not sec:
        return []

    def first_ratio(s):
        m = re.match(r"\s*\*{0,2}\s*(\d+)\s*/\s*(\d+)", s)
        return (int(m.group(1)), int(m.group(2))) if m else None

    rows, total = [], None
    for line in sec.group(1).splitlines():
        if not line.startswith("|"):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cols:
            continue
        if "累计" in cols[0]:
            total = first_ratio(cols[1]) if len(cols) > 1 else None
            continue
        if not re.search(r"(早|午|晚)报", cols[0]):
            continue
        r = first_ratio(cols[1]) if len(cols) > 1 else None
        if r:
            rows.append({"期次": cols[0], "ok": r[0], "n": r[1]})

    if total is None or not rows:
        return []

    def tally(sel):
        return sum(x["ok"] for x in sel), sum(x["n"] for x in sel)

    all_ok, all_n = tally(rows)
    main = [x for x in rows if not re.search(r"补编|重编", x["期次"])]
    main_ok, main_n = tally(main)

    if (all_ok, all_n) == total or (main_ok, main_n) == total:
        return []
    return [{
        "卡": os.path.basename(card),
        "累计记": f"{total[0]}/{total[1]}",
        "全部行": f"{all_ok}/{all_n}（{len(rows)} 行）",
        "主行": f"{main_ok}/{main_n}（{len(main)} 行）",
        "理由": "累计行与同表明细两种口径均不符",
    }]


# ---------- 6o / 复盘卡结构守卫 的判据常量（2026-12-09，措施 56） ----------
# 指标表每行 4 列：期次｜准时发布率｜复盘留痕率｜A 级差错
# 三问表每行 6 列：日期｜刊次｜最费时环节｜侥幸躲过的差错｜新学到的东西｜明日改进动作
CARD_COLS_IND = 4
CARD_COLS_ASK = 6

_SEC1 = r"##\s*一、[^\n]*\n(.*?)(?=\n##\s)"
_SEC2 = r"##\s*二、[^\n]*\n(.*?)(?=\n##\s)"
_HEADER_CELLS = {"日期", "期次", "刊次", "指标", "项目"}


def _split_md_row(line):
    """按未转义的竖线切单元格。`\\|`（Markdown 表格里的字面竖线）不切。

    为什么需要：措施 51 那次，格子里写正则字面量带裸竖线，一行被切成 7 列，
    于是"格式坏"被读成"没记录"。结构检查自己先得能正确切行。
    """
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, buf, esc = [], "", False
    for ch in s:
        if esc:
            buf += ch
            esc = False
        elif ch == "\\":
            buf += ch
            esc = True
        elif ch == "|":
            cells.append(buf)
            buf = ""
        else:
            buf += ch
    cells.append(buf)
    return [c.strip() for c in cells]


def card_layout_problems(text):
    """复盘卡结构守卫：每一行是否写在"它该在的那张表"里（措施 56，2026-12-09）。

    为什么要有这一项（连续三天的同一件事）：
        12-07 当日三问内容被追加到「四、月度小结」的 2 列表里，`review_covered()`
             只扫二节 → 报「三问仅 1 行」，人当场搬回二节。
        12-08 又是「补早报／午报三问行（原只 1 行→3 行）」。
        12-09 三问行写了 2 行（午报、晚报），**都落在「一、本期三个观察指标」
             的指标表里**（6 列），二节一行没有；早报那行根本没写。
        三天、三次，同一动作：**内容写对了，位置写错了。**

    为什么两套现成判据都看不见它：
        `daybrief.review_covered()` 按「节」扫描 —— 二节空，就报 0 行（对的，
            但它分不清"没写"与"写在别处"）。
        `check_on_time_ledger()` 按「列数」扫描 —— 只对一节的行判 4 列，
            6 列的行落进「未能判定·列数 6≠4」（也是对的，但它把这归成
            "没看成"，而不是"搬错表"）。
        两套判据各自都只看得见一半。而两者的输出合起来，最自然的读法是
        「今天三问一字未写」——于是人会去补写，**补写出来的重复行又会让
        累计更错**（12-08 就是补行只动明细、没重算累计）。

    判据（纯结构，不需要任何外部事实）：
        · 一节内出现列数 ≠ CARD_COLS_IND 的行 → 报，并指出它像几列表
        · 二节内出现列数 ≠ CARD_COLS_ASK 的行 → 报
        · 表头行、分隔行（`---`）、累计行不参与判定
    返回问题列表；空列表表示版面正确。
    """
    probs = []
    for sec_name, rx, expect in (
        ("一、指标表", _SEC1, CARD_COLS_IND),
        ("二、三问表", _SEC2, CARD_COLS_ASK),
    ):
        m = re.search(rx, text, flags=re.S)
        if not m:
            continue
        for line in m.group(1).splitlines():
            if not line.startswith("|"):
                continue
            cells = _split_md_row(line)
            if len(cells) < 2:
                continue
            first = cells[0].replace("*", "").strip()
            # 表头行与分隔行
            if first in _HEADER_CELLS:
                continue
            if all(set(c) <= set("-: ") for c in cells if c):
                continue
            # 累计行属指标表的合法行，列数固定 4，单独由 check_sum_rows 管
            if "累计" in first:
                continue
            n = len(cells)
            if n == expect:
                continue
            other = CARD_COLS_ASK if expect == CARD_COLS_IND else CARD_COLS_IND
            hint = ("看起来是三问表的 6 列行，应写在「二、三问记录」里"
                    if n == other and other == CARD_COLS_ASK
                    else ("看起来是指标表的 4 列行，应写在「一、本期三个观察指标」里"
                          if n == other
                          else "列数与本节规定不符，可能格内有裸竖线把行切开了"))
            probs.append({
                "节": sec_name,
                "行首": first[:22],
                "列数": n,
                "应": expect,
                "提示": hint,
            })
    return probs


# ---------- 6p / 复盘卡全文错位守卫（措施 62，2026-12-14） ----------
_SEC_NO = re.compile(r"^##\s+([一二三四五六七八九十]+)、")
_ONLY_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _card_sections(text):
    """逐行产出 (当前小节序号, 行)，小节序号取 `## 一、` 的「一」。"""
    cur = None
    for line in text.splitlines():
        m = _SEC_NO.match(line.strip())
        if m:
            cur = m.group(1)
        yield cur, line


def card_misplaced_rows(text):
    """措施 62：全文扫描——行写在了不属于它的小节就报（2026-12-14）。

    为什么要有这一项（措施 56 的盲区，第 50 周周学习点名的「下周第一项」）：
        12-07 三问写进「四、月度小结」当场搬回，却没立项；12-14 早报、午报
        两行三问内容齐全（6 列、日期＋刊次俱全），又被追加到文末「四、月度小结」
        的 2 列表下面。此时：
            daybrief.review_covered() 按「二、」节扫 → 报「三问 0 期，缺 2 期」；
            --ontime 措施 56 只扫「一、」「二、」两节 → 报「0 行错位」。
        两套判据各自都干净，合起来的读法却是「今天三问没写」——可内容明明写了。
        根因不是列数，是**位置**：56 的扫描范围本身就是错的边界，落在范围外的
        行等于不存在。这与措施 49（该有的行不进范围）同族，这次是「小节的边界」。

    判据（纯结构，不需要任何外部事实）：
        · 全文逐行跟踪当前 `## 一、` 的小节序号
        · 「三问行」= 6 列＋首列纯日期 YYYY-MM-DD＋第二列含刊次 → 必须在「二、」节
        · 「指标行」= 4 列＋首列「YYYY-MM-DD 早/午/晚报」 → 必须在「一、」节
        · 表头、分隔行、累计行、blockquote、列数不符的行不参与（交措施 56）
    返回问题列表；空列表表示三问与指标都写在正确的小节。
    """
    probs = []
    for sec, line in _card_sections(text):
        if not line.startswith("|"):
            continue
        cells = _split_md_row(line)
        if len(cells) < 2:
            continue
        first = cells[0].replace("*", "").strip()
        if first in _HEADER_CELLS or "累计" in first:
            continue
        if all(set(c) <= set("-: ") for c in cells if c):
            continue
        n = len(cells)
        where = sec or "文首（无任何小节）"
        if n == CARD_COLS_ASK and _ONLY_DATE.match(first) and KIND_RE.search(cells[1]):
            if sec != "二":
                probs.append({"节": where, "行首": first, "形态": "三问行（6 列）",
                              "应": "二、三问记录",
                              "提示": f"三问行写在「{where}」，应写在「二、三问记录」——内容写了，位置错了"})
        elif n == CARD_COLS_IND and KIND_RE.search(first) and re.search(r"\d{4}-\d{2}-\d{2}", first):
            if sec != "一":
                probs.append({"节": where, "行首": first, "形态": "指标行（4 列）",
                              "应": "一、本期三个观察指标",
                              "提示": f"指标行写在「{where}」，应写在「一、本期三个观察指标」——内容写了，位置错了"})
    return probs


KIND_RE = re.compile(r"(早|午|晚)报")


def check_card_layout(path=None):
    """读最新复盘卡，跑 card_layout_problems()。返回 (问题列表, 卡文件名)。"""
    import glob as _glob
    cards = sorted(_glob.glob(os.path.join(BASE, "07_临时", "日复盘卡_*.md")))
    if not cards:
        return [], None
    card = path or cards[-1]
    try:
        text = open(card, encoding="utf-8").read()
    except OSError:
        return [], os.path.basename(card)
    return card_layout_problems(text), os.path.basename(card)


def check_card_misplaced(path=None):
    """读最新复盘卡，跑 card_misplaced_rows()。返回 (问题列表, 卡文件名)。"""
    import glob as _glob
    cards = sorted(_glob.glob(os.path.join(BASE, "07_临时", "日复盘卡_*.md")))
    if not cards:
        return [], None
    card = path or cards[-1]
    try:
        text = open(card, encoding="utf-8").read()
    except OSError:
        return [], os.path.basename(card)
    return card_misplaced_rows(text), os.path.basename(card)


def check_missing_rows():
    """指标表「缺行」检测：被检查的行集合本身是否完整（措施 49，2026-12-04）。

    为什么要有这一项（第四天里第二次）：
        `check_on_time_ledger()` 的循环是「遍历卡里已经有的行，逐行拿日志去比」。
        被比对的**行集合**从未与 publish_timing.log 的 (日期,刊别) 全集对过账。
        于是 12-04 卡里只有晚报一行、早报（含补编）与午报两期整行缺失，
        而 `--ontime` 照样输出「共 3 处不一致」（全是 11 月历史项），
        对当日缺的两行一个字不提。**检查范围不在检查范围内，
        「没记」和「没问题」在输出上完全同形。**
        12-01 已缺过午报一行，当时靠人眼发现并手工补上——同一形态只是从
        缺一行长到缺两行。凡是靠人眼发现的缺口，第二天的形态一定更大。

    判据：以日志里出现过 finish 的 (期次日期, 刊别) 为全集，反查各月卡片的
    指标表覆盖情况，缺则报。补编/重编行与主行共用 (日期,刊别)，可正常抵扣。

    返回 (需处理, 历史)。只读不写。
    """
    import glob as _glob
    log = os.path.join(BASE, "07_临时", "publish_timing.log")
    if not os.path.isfile(log):
        return [], []
    # 【措施 53】全集口径改为「该记的期次」而不是「成功推送的期次」。
    # 旧版只收 action == "finish"，于是 12-06 晚报（两次 finish-FAILED、
    # 读者零收到）从全集里消失——**它恰恰是最该有一行记录的那种**：
    # 出了刊、没送达，指标表不记它就是在掩盖事故。
    # 与 daybrief._should_record() 必须同口径，两处若各写一套就又回到
    # 「同一份卡两个读数端打架」。这里直接复用 daybrief 的实现。
    fin = set()
    try:
        sys.path.insert(0, BASE)
        import daybrief as _db
        # 【措施 53】归档根必须跟着 BASE 走。测试与部署都可能把整个仓库
        # 换到别处，若 _should_record 仍读 daybrief 模块内的真实 ARCHIVE，
        # 临时仓库里没稿、真实仓库有稿，样本会被真实数据污染。
        _o_arc, _o_tmp = _db.ARCHIVE, _db.TMP
        _db.ARCHIVE = os.path.join(BASE, "05_归档")
        _db.TMP = os.path.join(BASE, "07_临时")
        try:
            # 【措施 53】期次日期必须从**文件名**抽，不能从行首时间戳抽。
            # 旧写法 `re.search(r"(\d{4}-\d{2}-\d{2})", l)` 取到的是
            # q[0][:10]（推送时刻的日期）——跨日补推那一笔时间戳是次日、
            # 文件名却是前一日，于是 (前一日期次) 整期漏进全集，
            # 该期的缺行也就永远报不出来。日期来源错了，分母就少了一期。
            _days = set()
            for _l in open(log, encoding="utf-8", errors="replace"):
                _m = re.search(r"新闻[早午晚]报_(\d{4}-\d{2}-\d{2})\.md", _l)
                if _m:
                    _days.add(_m.group(1))
            for d in sorted(_days):
                for k in _db._should_record(d):
                    fin.add((d, k))
        finally:
            _db.ARCHIVE, _db.TMP = _o_arc, _o_tmp
    except Exception:
        # 兜底：退回旧口径。宁可少查，不许因为导入失败把整项检查静默跳过。
        for line in open(log, encoding="utf-8", errors="replace"):
            p = line.rstrip("\n").split("\t")
            if len(p) < 3 or p[2] != "finish":
                continue
            m = re.search(r"新闻(早|午|晚)报_(\d{4}-\d{2}-\d{2})", p[1])
            if m:
                fin.add((m.group(2), m.group(1) + "报"))
    cov = set()
    for card in sorted(_glob.glob(os.path.join(BASE, "07_临时", "日复盘卡_*.md"))):
        text = open(card, encoding="utf-8").read()
        sec = re.search(r"##\s*一、[^\n]*\n(.*?)(?=\n##\s)", text, flags=re.S)
        if not sec:
            continue
        for line in sec.group(1).splitlines():
            if not line.startswith("| 2026-"):
                continue
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            km = re.search(r"(早|午|晚)报", cols[0])
            if not km:
                continue
            # 列数≠4 的行照样算「已覆盖」：期次写得出来，只是格数坏了。
            # 它的处置（补列）与「整行没记」（补行）完全不同，`--ontime`
            # 的 skipped 段已单列报「列数≠4」。此处若再判缺行，
            # 就把「格式坏」说成「没记」——正是今天要修的那个病。
            cov.add((cols[0][:10], km.group(1) + "报"))
    miss = sorted(fin - cov)
    now = [x for x in miss if x[0] >= CARD_EPOCH]
    old = [x for x in miss if x[0] < CARD_EPOCH]
    return now, old


def check_missing_issue(day=None):
    """应出刊三刊中「零痕迹」缺刊检测（措施 60，2026-12-12）。

    12-12 午报全天零痕迹：publish_timing.log 里没有 stage／finish／拦截，
    05_归档里没有成稿，07_临时里没有留痕单。daybrief 第一节如实印了
    「未出刊」，但只有在 21:15 有人跑全天总结时才被看见——12:30 到 21:15
    近九小时，没有任何一处主动报「今天少了一刊」。

    根因是所有读数端都以「已存在的记录」为遍历起点：日志里有的刊才印，
    卡里有的行才比，归档里有的稿才数。「今天应出三刊」这个应然集合
    从来没被谁拿来做过减法——与措施 49／51／53 同族，但这次缺席的是
    期次本身，不是行、不是分母。

    判据：三刊固定集合中，同时满足「无成稿 + 日志无该刊任何动作 + 无留痕单」
    才判缺。finish-FAILED 有日志痕迹，不算缺刊——那是「出了没送到」，
    由 daybrief 第二节单列，混为一谈会把最该记的事故说成「没出刊」。

    返回 [(day, kind, detail), ...]。只读不写。
    """
    import datetime as _dt
    d = day or _dt.date.today().isoformat()
    tmp = os.path.join(BASE, "07_临时")
    arc = os.path.join(BASE, "05_归档")
    log = os.path.join(tmp, "publish_timing.log")
    out = []
    for kind in ("新闻早报", "新闻午报", "新闻晚报"):
        paper = any(os.path.isfile(os.path.join(root, f"{kind}_{d}.md"))
                    for root in (arc, tmp))
        trace = any(os.path.isfile(os.path.join(root, f"留痕_{d}_{kind}.md"))
                    for root in (arc, tmp))
        acts = []
        if os.path.isfile(log):
            for line in open(log, encoding="utf-8", errors="replace"):
                q = line.rstrip("\n").split("\t")
                if len(q) >= 3 and q[0][:10] == d and kind in q[1]:
                    acts.append(q[2])
        if not paper and not trace and not acts:
            out.append((d, kind, "无成稿／无日志／无留痕单"))
    return out


def check_missing_streak(day=None, lookback=7):
    """连续缺刊检测（措施 61，2026-12-13）。

    12-12 午报零痕迹缺刊，12-13 午报又零痕迹缺刊。措施 60 每天各报一次
    「缺刊 1 期」，两次都对，但**「连续两天」这件事没有任何一处报出来**——
    12-12 全天总结靠人写「12-06 同为午报缺席，6 天内第 2 次」，12-13 又靠人
    重新数一遍。规范说「连续 3 天同类直接立项」，可这个「连续」始终是人工数
    的。本项把跨期规律交给机器：从第 N 天的缺刊期次往前逐日回溯，数连续缺
    刊天数，≥2 天即报。

    判据（只从当日缺刊出发，不主动扫历史，避免噪声）：
      ① 当日该期次须经 check_missing_issue 判为缺（三处全无痕）；
      ② 往前逐日回溯，任一天该刊有任一痕迹即中断——只数紧邻的连续段；
      ③ 连续 ≥2 天报，1 天不报（偶发归措施 60，连续才是重复信号）；
      ④ 回溯上限 lookback 天，防无限回溯。
    复用 check_missing_issue 的单日判定，不另起口径（同一事实只准一个判据）。
    返回 [(day, kind, streak, why), ...]。只读不写。
    """
    import datetime as _dt
    d = day or _dt.date.today().isoformat()
    out = []
    today_missing = {k: why for _dd, k, why in check_missing_issue(d)}
    if not today_missing:
        return out
    base_day = _dt.date.fromisoformat(d)
    for kind, why in sorted(today_missing.items()):
        streak = 1
        for back in range(1, lookback + 1):
            prev = (base_day - _dt.timedelta(days=back)).isoformat()
            if kind in {k for _dd, k, _w in check_missing_issue(prev)}:
                streak += 1
            else:
                break
        if streak >= 2:
            out.append((d, kind, streak, why))
    return out


def missed_exclusivity_problems(missed, failed, stat):
    """措施 63 纯判据：漏发表与推送失败表必须互斥（2026-12-15）。

    背景：missed.py 的 docstring 明写 finish-FAILED「不算漏发……处置不同
    （重推 vs 补跑），故单独统计不混进来」，但 scan() 只排 `sent`，
    12-15 午报、晚报各有 2 笔 finish-FAILED、零成功 finish，于是同时
    落进「漏发 4 刊」与「推送失败 2 刊」，异常清单第 6、7 条把同一件事
    数两遍、还配了相反处置。两表互斥是纯结构性质，不依赖外部事实。

    入参：missed / failed 均为 (日期, 刊次) 元组列表（missed.scan 前两项），
          stat 为其第三项 dict，其中 fail 映射记录失败尝试。
    返回 [(日期, 刊次, 理由)]，空列表为干净。
    """
    bad = []
    ms, fs = set(missed or []), set(failed or [])
    fail_map = (stat or {}).get("fail") or {}
    for k in sorted(ms | fs):
        in_m, in_f = k in ms, k in fs
        has_fail = k in fail_map
        if in_m and in_f:
            bad.append((k[0], k[1],
                        "同一期同时进漏发与推送失败两表：补跑 vs 重推，处置相反"))
        elif in_m and has_fail:
            bad.append((k[0], k[1],
                        f"台账有 {len(fail_map[k])} 笔 finish-FAILED 却判漏发"))
        elif in_f and not has_fail:
            bad.append((k[0], k[1], "推送失败表内无 finish-FAILED 记录"))
    return bad


def check_missed_exclusivity():
    """读真实台账跑措施 63；缺文件／模块不可用时返回空（不臆造问题）。"""
    try:
        import missed as missed_mod
        m, f, st = missed_mod.scan()
    except Exception:
        return []
    return missed_exclusivity_problems(m, f, st)


def sync_check(day=None):
    """7b 成稿与已部署文章页的条目数对账（2026-11-30 新增）。

    为什么要有这一项（本期最贵的一课）：
        11-30 晚报 21:00 准点 finish，站点上线，链接验活 74 条全 200，
        门禁、留痕、机检、验活**五道关全绿**——但页面上只有 60 条，
        归档成稿有 72 条。差异在于 21:00 后又补采 12 条（金正恩访华、
        个税确认、地方债、理财回撤、杜特尔特受审、印尼叛国案…），
        稿子改了、站没重跑，22 分钟后才补上。
        根因不是谁马虎，是**没有任何一项在问「页面还是不是这份稿」**：
        验活验的是稿里的链接，不是稿有没有上线；门禁看的是文件；
        daybrief 看的是日志里有没有 finish。

    判据：按 ## 分节把成稿条目数与 pages/<kind>-<day>.html 的
    <div class="item"> 数逐节比对，不等即报 A。
    只读不写。无页面文件（尚未 --stage）时返回 None，不误报。
    """
    if not day:
        day = datetime.date.today().strftime("%Y-%m-%d")
    PREFIX = {"新闻早报": "morning", "新闻午报": "noon", "新闻晚报": "evening"}
    out = []
    for kind, pre in PREFIX.items():
        md = os.path.join(BASE, "05_归档", day[:7], f"{kind}_{day}.md")
        hp = os.path.join(BASE, "06_文章页", f"{pre}-{day}.html")
        if not (os.path.isfile(md) and os.path.isfile(hp)):
            continue
        try:
            mds = open(md, encoding="utf-8").read()
            htm = open(hp, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        mc = {}
        for blk in re.split(r"^## ", mds, flags=re.M)[1:]:
            t = re.sub(r"^[一二三四五六七八九十]+、", "", blk.split("\n")[0].strip())
            mc[t] = (len(re.findall(r"^- \*\*", blk, re.M))
                     + len(re.findall(r"^\d+\. \*\*", blk, re.M)))
        hc = {}
        for m in re.finditer(r"<h2>(.*?)</h2>", htm):
            st = m.end()
            nx = htm.find("<h2>", st)
            blk = htm[st:nx if nx > 0 else len(htm)]
            hc[m.group(1).strip()] = blk.count('<div class="item">')
        diff = {k: (mc.get(k, 0), hc.get(k, 0))
                for k in set(mc) | set(hc) if mc.get(k, 0) != hc.get(k, 0)}
        out.append({"刊": kind, "稿": sum(mc.values()), "页": sum(hc.values()),
                    "差异": diff, "md": md, "html": hp})
    return out


def check_publish_sync(day=None):
    """7b 的命令行包装：把 sync_check 的结果打成人能读的话。返回问题数。"""
    rows = sync_check(day)
    if not rows:
        print("  ⚠ 当日无成稿或文章页，跳过分段同步核对")
        return 0
    bad = 0
    for r in rows:
        if r["稿"] == r["页"]:
            print(f"  ✅ {r['刊']}　成稿 {r['稿']} 条＝页面 {r['页']} 条")
            continue
        bad += 1
        print(f"  [A] {r['刊']}　成稿 {r['稿']} 条，页面只有 {r['页']} 条"
              f"（差 {r['稿'] - r['页']} 条）——页面不是这份稿")
        for k, (a, b) in sorted(r["差异"].items(), key=lambda x: -abs(x[1][0] - x[1][1])):
            print(f"        · 「{k}」成稿 {a} 条／页面 {b} 条")
        print(f"        → 重跑 publish.py --stage 后复验：{os.path.basename(r['html'])}")
    return bad


def audit_ledger(path=None):
    """台账体检（2026-11-28 新增，源自措施 1—3 清理时的发现）。

    查三件事，全是清理那三条时暴露的管理漏洞：

      ① 伪状态：出现"待观察""已纳入规范""已纳入门禁"等不可判定状态。
         这类状态既不是做了也不是没做，等于装箱封存，没人会回来拆。
         措施 1、2、3 都在这里停了 8 天，其中措施 2 其实早已实现。

      ② 同义重复：两条措施描述高度重合（同一件事两个编号）。
         措施 3 与措施 18 就是这样——直接造成"这条挂了 8 天"的误判。

      ③ 已落地但指不出位置：验证栏没写文件／行号／函数名的，可能是空口落地。

    返回 0 干净；1 有问题。
    """
    ledger = path or os.path.join(BASE, "04_模板", "04_错情台账.md")
    if not os.path.isfile(ledger):
        print(f"找不到台账：{ledger}")
        return 2

    text = open(ledger, encoding="utf-8").read()
    rows = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|(.+)$", line)
        if not m:
            continue
        cols = [c.strip() for c in m.group(2).strip().strip("|").split("|")]
        if len(cols) < 4:
            continue
        rows.append({"no": int(m.group(1)), "name": cols[0],
                     "status": cols[-2], "evidence": cols[-1]})

    print(f"台账体检　{os.path.basename(ledger)}")
    print(f"措施 {len(rows)} 条\n")

    BAD_STATUS = ["待观察", "已纳入规范", "已纳入门禁"]
    problems = 0

    # ① 伪状态
    fake = [r for r in rows if any(b in r["status"] for b in BAD_STATUS)]
    print("【① 伪状态检查】")
    if fake:
        problems += len(fake)
        for r in fake:
            print(f"  ✗ 措施 {r['no']}「{r['name'][:26]}」状态为「{r['status']}」")
        print("    → 须改为：待落地（附交付物）／已落地（附位置）／已验证有效／已废弃（附理由）")
    else:
        print("  ✅ 无伪状态，全部可判定")

    # ② 同义重复（名字字符级重合度）
    print("\n【② 同义重复检查】")
    dup = 0
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            a, b = rows[i]["name"], rows[j]["name"]
            if len(a) < 6 or len(b) < 6:
                continue
            sa, sb = set(a), set(b)
            jac = len(sa & sb) / len(sa | sb)
            if jac > 0.55:
                dup += 1
                print(f"  ⚠ 措施 {rows[i]['no']} 与 {rows[j]['no']} 高度重合（{jac:.0%}）")
                print(f"      {a[:34]}")
                print(f"      {b[:34]}")
    if not dup:
        print("  ✅ 未发现同义重复")
    problems += dup

    # ③ 已落地却指不出位置
    # 判定放宽过一次：首版要求必须写文件名或行号，结果误报 11 条——像措施 4
    # 的"四期回溯核对，首轮抓出 2 处 A 级"已是扎实证据，只是没提函数名。
    # 真正的空口落地长这样："已落地""已纳入规范"就完了，没有任何验证描述。
    # 所以判据改为：**有具体数字／文件名／行号／函数名任一即可**，都没有才报。
    print("\n【③ 落地证据检查】")
    vague = []
    for r in rows:
        if "已落地" not in r["status"] and "已验证" not in r["status"]:
            continue
        ev = r["evidence"]
        has_proof = bool(re.search(
            r"\.py|\.md|第\s*\d+\s*行|行\s*\d+|v\d\.\d|def\s+\w+|\w+\(\)|措施\s*\d+"
            r"|\d+\s*(?:条|处|期|轮|组|项|个|次|家|分|秒|字)"
            r"|\d+\s*/\s*\d+"                # 比例型证据：51/51、19/19
            r"|\d+\s*(?:→|->)\s*\d+"         # 对比型证据：74→58、18→14
            r"|[A-Za-z0-9_]+\.[a-z]{2,4}/",  # 域名型证据：news.qq.com/...
            ev))
        if not has_proof:
            vague.append(r)
    if vague:
        problems += len(vague)
        for r in vague:
            print(f"  ⚠ 措施 {r['no']}「{r['name'][:26]}」称已落地，但验证栏无任何具体证据")
        print("    → 补一句验证结果（抓到几条／跑了多少期／改在哪个文件）")
    else:
        print("  ✅ 已落地项均有具体验证证据")

    print()
    if problems:
        print(f"共 {problems} 处待处理。")
        return 1
    print("✅ 台账体检通过。")
    return 0


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2

    # 【--help 与未知参数 v2.8】2026-12-04。
    # 原先 `python selfcheck.py --help` 直接抛 FileNotFoundError——
    # 脚本把 `--help` 当成成稿路径去 open()。一个查询工具在自己的
    # 帮助参数上崩溃，说明入口从未做过参数校验。
    # 更要紧的是：未知参数原先会落到"当作成稿路径"分支，
    # 若参数碰巧是个存在的文件，就会对它跑全套机检——意图与实做不符。
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        print("\n常用开关：")
        print("  --links        链接验活（GET＋内容核验）")
        print("  --fix-links    按全文重算并回写文末链接数")
        print("  --strict       跳过存量稿豁免，全额执行新标准（终检当期稿必用）")
        print("  --no-title     跳过链接内容核验（会显式声明已跳过）")
        print("  --all          核对 05_归档 下全部成稿")
        print("  --audit        错情台账体检（伪状态／同义重复／空口落地）")
        print("  --sync         成稿↔已部署页面条目数对账")
        print("  --ontime       准时率指标表与发布日志对账")
        print("  --limit N      验活链接数上限（调试用）")
        return 0
    KNOWN = {"--links", "--fix-links", "--strict", "--no-title", "--all",
             "--audit", "--sync", "--ontime", "--limit", "-h", "--help"}
    unknown = [a for a in args if a.startswith("-") and a.split("=")[0] not in KNOWN]
    if unknown:
        print(f"  ✗ 未知参数：{'、'.join(unknown)}")
        print("    本次未执行任何检查。可用开关见 python selfcheck.py --help")
        return 2

    if "--audit" in args:
        rest = [a for a in args if a != "--audit"]
        return audit_ledger(rest[0] if rest else None)

    # 7b（2026-11-30）：成稿与已部署页面的条目数对账。
    # 单独开关，因为查的是「交付物」而非「稿本身」，与成稿机检并列。
    if "--sync" in args:
        rest = [a for a in args if not a.startswith("--")]
        day = rest[0] if rest and re.match(r"^\d{4}-\d{2}-\d{2}$", rest[0]) else None
        print(f"selfcheck.py {VERSION}　成稿↔页面同步核对（{day or '今日'}）")
        print("=" * 68)
        bad = check_publish_sync(day)
        print("=" * 68)
        if bad:
            print(f"共 {bad} 期页面与成稿不一致，交付物不是成稿，须重跑 --stage。")
            return 1
        print("✅ 三刊页面与成稿条目数一致")
        return 0

    # 措施 26（2026-11-29）：指标表准时率与发布日志对账。
    # 单独开关，因为查的是 07_临时/日复盘卡 而非成稿，与成稿机检并列。
    if "--ontime" in args:
        probs = check_on_time_ledger()
        print(f"selfcheck.py {VERSION}　准时率对账")
        print("=" * 68)
        # 【措施 34】跳过的行也要报。旧版只报"不一致"，不报"没看成"，
        # 于是 9 行里 6 行被格式挡在门外时，输出仍是「共 3 处不一致」，
        # 看起来比实际更干净——静默跳过让"没查到"和"没问题"长得一样。
        skipped = getattr(check_on_time_ledger, "skipped", [])
        if skipped:
            print(f"  ⚠ {len(skipped)} 行未能判定（不是「没问题」，是「没看成」）：")
            for name, why in skipped:
                print(f"      · {name}｜{why}")
        # 【措施 60】零痕迹缺刊。必须排在最前面：这是比「卡里缺行」更上游的
        # 事实——一期根本没出，卡里当然没有它的行；若先报缺行，人会去补行，
        # 补出来的就是编造的记录（12-06 午报未出刊时差点这样做）。
        zero = check_missing_issue()
        if zero:
            print(f"  [A] 零痕迹缺刊 {len(zero)} 期（应出三刊但成稿／日志／留痕单全无）：")
            for _d, _k, _why in zero:
                print(f"      · {_d} {_k}｜{_why}")
        else:
            print("  · 当日三刊均有痕迹（成稿／日志／留痕单任一）")
        # 【措施 61】连续缺刊：跨期规律，单日的措施 60 报不出来。
        # 12-12、12-13 午报连缺两天，两个单日报警都对，但「连续」没人报。
        streak = check_missing_streak()
        if streak:
            print(f"  [A] 连续缺刊 {len(streak)} 期（往前逐日回溯，紧邻缺刊 ≥2 天）：")
            for _d, _k, _n, _why in streak:
                print(f"      · {_d} {_k}｜连续 {_n} 天零痕迹｜{_why}")
        # 【措施 63】漏发／推送失败两表互斥。与缺刊同属台账读数端，
        # 排在卡片结构检查之前：两表重叠时异常清单会把一件事报两遍、
        # 处置还相反（补跑 vs 重推），必须先于缺行／累计被人看见。
        overlap = check_missed_exclusivity()
        if overlap:
            print(f"  [A] 漏发与推送失败两表互斥失败 {len(overlap)} 期：")
            for _d, _k, _why in overlap:
                print(f"      · {_d} {_k}｜{_why}")
        else:
            print("  · 漏发与推送失败两表互斥（未见同期刊双计）")
        # 【措施 56】版面守卫：行写在了错的那张表里。必须排在「一致」判定
        # 之前，也必须排在缺行／累计之前——因为「三问写在指标表里」会同时
        # 制造两个假象：二节"一行没写"（缺），和指标表多出 6 列行（乱）。
        # 12-09 就是这样：daybrief 报「三问 0 行」，--ontime 报「列数 6≠4」，
        # 两条输出各自都对，合起来的自然读法却是「今天三问一字未写」。
        layout_bad, card_name = check_card_layout()
        if layout_bad:
            print(f"  [A] {card_name} 版面错位 {len(layout_bad)} 行"
                  f"——内容写了，但写在了错的那张表里：")
            for b in layout_bad:
                print(f"      · 「{b['节']}」{b['行首']}：{b['列数']} 列（应 {b['应']} 列）"
                      f"｜{b['提示']}")
            print("=" * 68)
            print(f"共 {len(layout_bad)} 行错位。搬回对应小节后重跑，"
                  f"不要另补新行（补行会让累计再错一次）。")
            return 1
        # 【措施 62】全文错位守卫：56 只扫一／二两节，落在四、月度小结等
        # 范围外的行它看不见（12-14 两行三问就落在四节，56 报 0 行错位，
        # daybrief 却报「三问 0 期缺 2 期」）。必须同样排在缺行／累计之前。
        misplaced, card_name2 = check_card_misplaced()
        if misplaced:
            print(f"  [A] {card_name2} 全文错位 {len(misplaced)} 行"
                  f"——内容写了，却落在不属于它的小节：")
            for b in misplaced:
                print(f"      · 「{b['节']}」{b['行首']}（{b['形态']}）：{b['提示']}")
            print("=" * 68)
            print(f"共 {len(misplaced)} 行落错小节。整行搬回「{misplaced[0]['应']}」后重跑，"
                  f"不要另补新行（补行会让累计再错一次）。")
            return 1
        # 【措施 49】缺行检测。必须排在「一致」判定之前——否则「一行都没记」
        # 会走进下面的 `✅ 一致` 分支，成为最干净的一次假通过。
        now_miss, old_miss = check_missing_rows()
        if old_miss:
            print(f"  · 历史缺行 {len(old_miss)} 处（早于 {CARD_EPOCH} 建卡日，不计入本次）：")
            for d, k in old_miss:
                print(f"      · {d} {k}")
        if now_miss:
            print(f"  [A] {len(now_miss)} 期有发布日志却无指标表行——"
                  f"没记≠没问题，检查范围本身就少了两期：")
            for d, k in now_miss:
                print(f"      · {d} {k}")
            print("=" * 68)
            print(f"共 {len(now_miss)} 期缺行。请补进日复盘卡指标表后重跑。")
            return 1
        # 【措施 51】累计行对账。必须排在「一致」判定之前——否则明细全错、
        # 累计也全错时，两张表互相"验证"通过，输出仍然✅。这一项查的是
        # 「汇总数是否由它自己的明细算出来」，不需要任何外部事实。
        sum_bad = check_sum_rows()
        if sum_bad:
            for b in sum_bad:
                print(f"  [A] {b['卡']} 累计行 {b['累计记']} 与明细不符："
                      f"全部行 {b['全部行']}、主行 {b['主行']}")
                print(f"      理由：{b['理由']}")
            print("=" * 68)
            print("共 1 处累计错。累计必须由明细求和得出，不许手填。")
            return 1
        if not probs:
            print("  ✅ 指标表与发布日志一致（期次行齐全）")
            return 0
        for p in probs:
            print(f"  [A] {p['日期']} {p['刊']}：卡记 {p['卡记']}，"
                  f"日志 finish {p['日志finish']}，应为 {p['应为']}")
            print(f"      理由：{p['理由']}")
        print("=" * 68)
        print(f"共 {len(probs)} 处不一致。口径须统一为"
              f"「publish_timing.log 最后一笔 finish，晚 ≤10 分钟为准时」。")
        return 1

    global STRICT
    do_link = "--links" in args
    no_title = "--no-title" in args
    do_fix = "--fix-links" in args
    STRICT = "--strict" in args
    args = [a for a in args if a not in ("--links", "--no-title", "--strict", "--fix-links")]
    limit = None
    for a in args[:]:
        if a.startswith("--limit="):
            limit = int(a.split("=")[1])
            args.remove(a)

    if not args:
        print(__doc__)
        return 2
    if args[0] == "--all":
        files = sorted(glob.glob(os.path.join(BASE, "05_归档", "**", "*.md"), recursive=True))
        files = [f for f in files if "索引" not in os.path.basename(f)]
    else:
        files = args

    print(f"selfcheck.py {VERSION}")
    total_a = 0
    manual_n = 0
    n_upg = 0
    for f in files:
        # 措施 18：--fix-links 先把文末链接数按全文重算回写，再跑机检
        if do_fix:
            o, n, changed = fix_link_count(f)
            if changed:
                print(f"  ✎ 链接数回写：{o} → {n}（{os.path.basename(f)}）")
        # 6e 需要「链接实际标题」，只有在 --links 验活时才有；故验活先跑，
        # 回填 _agg_titles 后再 check()。这样 check() 本身不发网络请求，
        # 不带 --links 时 6e 静默跳过（宁可漏报，不让机检变慢）。
        _agg_titles.clear()
        if do_link and not no_title:
            run_links_first = verify_links(f, limit=limit, titles=True)
        else:
            run_links_first = None
        r = check(f)
        print("=" * 68)
        print(f"《{r['name']}》")
        s = r["stats"]
        print(f"  统计：{s['节']}/10 节 ｜ 速览 {s['速览条数']} 条 ｜ 来源标注 {s['来源标注']} 处"
              f" ｜ 链接 {s['链接']}（唯一 {s['唯一链接']}）｜ {s['字数']} 字")
        if not r["issues"] and not r["warns"]:
            print("  ✅ 全部机检项通过")
        for lv, item, msg in r["issues"]:
            print(f"  [{lv}] {item}：{msg}")
        for lv, item, msg in r["warns"]:
            print(f"  ({lv}) {item}：{msg}")
        total_a += sum(1 for lv, _, _ in r["issues"] if lv == "A")

        if do_link:
            print("  —— 链接验活（GET＋内容核验）——", flush=True)
            v = run_links_first if run_links_first is not None else \
                verify_links(f, limit=limit, titles=not no_title)
            n = v["n"]
            if n == 0:
                total_a += 1
                print("  [A] 链接：验活输入为空，结果不可信")
            else:
                good = n - len(v["bad"]) - len(v["manual"])
                if no_title:
                    print(f"  验活：{v['ok']}/{n} 返回 200 ｜ ⚠ 已跳过内容核验（--no-title），"
                          f"仅证明链接可达，不证明内容对得上")
                else:
                    print(f"  验活：{v['ok']}/{n} 返回 200 ｜ 内容确认：{good}/{n} ｜ "
                          f"待人工复核：{len(v['manual'])} ｜ 假活链：{len(v['bad'])}")
                for u, code, note in v["fails"]:
                    total_a += 1
                    print(f"  [A] 失效链接 {code} {note}：{u}")
                for u, t in v["bad"]:
                    total_a += 1
                    print(f"  [A] 假活链（标题即错误页）：{t} → {u}")
                for u, note in v["upgraded"]:
                    n_upg += 1
                    print(f"  (C) 协议：{note} → {u}")
                if v["manual"]:
                    print(f"  [待复核] 以下 {len(v['manual'])} 条取不到正文，多为反爬拦截或JS渲染，"
                          f"非失效；须人工在浏览器打开确认后再签发：")
                    for u, note in v["manual"]:
                        manual_n += 1
                        print(f"      · {note}：{u}")

    print("=" * 68)
    print(f"共核对 {len(files)} 期，A 级问题 {total_a} 项"
          f" ｜ 待人工复核 {manual_n} 条 ｜ 协议待改 {n_upg} 条")
    if manual_n:
        print("说明：待复核项不等于失效。反爬验证页、JS 渲染页、客户端 H5 首页"
              "均取不到 <title>，但链接本身有效；")
        print("      必须人工开浏览器确认内容对得上，确认后本条不构成 A 级。")
    return 1 if total_a else 0


if __name__ == "__main__":
    sys.exit(main())