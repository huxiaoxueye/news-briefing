#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""措施 49 专项自检：官方机构标注被替换为非官方域名（selfcheck 6l）
＋ 汇编源跨刊黑名单（selfcheck 6d 加严）

【为什么需要 6l】
2026-12-05 全量梳理（38 篇、2499 条链接、269 个域名）时发现一类新问题，
它比 6i/6j 更严重——**不是冒充媒体，而是替代了官方原文**：

  | 稿件标注       | 实际域名                | 真实性质                     |
  |----------------|-------------------------|------------------------------|
  | 商务部公告     | shanghaiinvest.com      | 商业转载站（页面自带官方PDF链）|
  | 财新 PMI 51.6  | iux24.com               | 内容农场，改写自标普全球      |
  | DDR5 现货价    | memoryindex.io          | 付费数据转售站                |
  | OPEC+ 配额     | rocketparrot.com        | 机构不明                      |

这四条全是《信源库》8.1 强制双源交叉的类别（宏观数据、重大政策、海外政治），
而 2.1/2.2 明确写「官方原文为最高效力」「数字逐字比对」。
6i/6j 处理的是「媒体名标错」——读者仍能看到内容；
6l 处理的是「把 S 级官方原文换成了第三方页面」——读者看到的是二手转述。

【与 6i/6j 的分工】
6l 只管**官方机构**（S 级），6i/6j 只管**媒体转载**。
故 6l 的机构词表**不含**新华社/人民日报/央视——那是媒体，属 6i/6j 管辖。
两者正交，互不重叠。

【为什么用结构判据而非逐字黑名单】
diffcheck 的主体提取已三次踩坑：子串黑名单把「数据港」被"数据"误杀、
单字黑名单被"港"误杀、位置判断在「数据港」与「上交所向剑桥科技」上完全相反。
6l 的判据是 **机构词 × 官方域名白名单** 的交叉，不是黑名单，
故不会重蹈覆辙。

【判据来源】
全部直接引用 selfcheck 的模块级常量，不在测试内重写判据。
（draftcheck / test_emfeed42 / test_emfeed43 三次踩过"测试自己抄一份"的坑。）
"""
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import selfcheck as sc  # noqa: E402

CASES = []


def check(name, cond, detail=""):
    CASES.append((name, bool(cond), detail))


# ================================================================ 6l 判据常量

check("OFFICIAL_ORG 匹配官方机构名",
      all(sc.OFFICIAL_ORG.search(n) for n in (
          "商务部", "商务部公告", "证监会", "央行", "中国人民银行",
          "国家统计局", "发改委", "财政部", "工信部", "海关总署",
          "国家能源局", "外交部", "国务院", "中国政府网", "国资委",
          "金融监管总局", "国家外汇局", "自然资源部", "生态环境部",
          "住建部", "国家数据局", "上交所", "深交所", "北交所",
          "巨潮资讯", "全国人大", "国家网信办")))

check("OFFICIAL_ORG **不含媒体名**（那是 6i/6j 的管辖范围）",
      not any(sc.OFFICIAL_ORG.search(n) for n in (
          "新华社", "人民日报", "央视新闻", "央视网", "财联社",
          "证券时报", "上海证券报", "中国证券报", "新华财经",
          "央广网", "中国经济网", "光明网", "中国新闻网", "澎湃新闻",
          "华尔街见闻", "东方财富", "新浪财经", "同花顺", "金十数据")),
      "6l 与 6i/6j 必须正交：媒体名归 6i/6j")

check("OFFICIAL_ORG 不匹配含机构词的普通媒体标注",
      not any(sc.OFFICIAL_ORG.search(n) for n in (
          "中国经济网", "中国工业报", "经济参考报", "能源杂志",
          "中国财经报", "财联社电报")))

check("OFFICIAL_DOMAINS 覆盖全部 S 级官方域名",
      all(sc.is_official_domain(u) for u in (
          "https://www.gov.cn/yaowen/x.htm",
          "https://www.pbc.gov.cn/x.htm",
          "https://www.csrc.gov.cn/csrc/c100028/x.shtml",
          "https://www.mofcom.gov.cn/x.htm",
          "https://trb.mofcom.gov.cn/myjjdc/art/2026/x.html",
          "https://www.stats.gov.cn/x.htm",
          "https://www.ndrc.gov.cn/x.htm",
          "https://www.mof.gov.cn/x.htm",
          "https://www.miit.gov.cn/x.htm",
          "https://www.customs.gov.cn/x.htm",
          "https://www.nea.gov.cn/x.htm",
          "https://www.mfa.gov.cn/x.htm",
          "https://www.safe.gov.cn/x.htm",
          "https://www.nfra.gov.cn/x.htm",
          "https://www.mohurd.gov.cn/x.htm",
          "https://www.mnr.gov.cn/x.htm",
          "https://www.mee.gov.cn/x.htm",
          "https://www.nda.gov.cn/x.htm",
          "https://www.sse.com.cn/x.htm",
          "https://www.szse.cn/x.htm",
          "https://www.bse.cn/x.htm",
          "https://www.cninfo.com.cn/x.htm",
          "https://static.cninfo.com.cn/finalpage/2026-12-05/1.PDF",
          "https://www.chinamoney.com.cn/x.htm",
          "https://www.npc.gov.cn/x.htm")))

check("OFFICIAL_DOMAINS **子域名可匹配**（trb.mofcom.gov.cn 这类必须放行）",
      sc.is_official_domain("https://trb.mofcom.gov.cn/myjjdc/art/2026/art_x.html"),
      "实测 11-30 晚报有「商务部贸易救济调查局」→trb.mofcom.gov.cn，误拦就是错")

check("OFFICIAL_DOMAINS 放行地方政府网（*.gov.cn）",
      sc.is_official_domain("https://www.cq.gov.cn/x.htm"))

check("OFFICIAL_DOMAINS **不**放行非官方域名",
      not any(sc.is_official_domain(u) for u in (
          "https://www.shanghaiinvest.com/cn/viewfile.php?id=22087",
          "https://www.iux24.com/news/x",
          "https://memoryindex.io/zh/ddr5-price",
          "https://rocketparrot.com/rocketparrot-standalone/x",
          "https://news.qq.com/rain/a/20261126A08T1000",
          "https://www.ce.cn/xwzx/gnsz/gdxw/x.shtml",
          "https://www.cls.cn/detail/x",
          "https://www.cnfin.com/x",
          "https://www.cnr.cn/x.shtml",
          "https://m.10jqka.com.cn/20261126/x.shtml",
          "https://www.macaodaily.com/content/x.html")))

check("官方域名后缀匹配不会被相似域名骗过",
      not sc.is_official_domain("https://www.gov.cn.evil.com/x")
      and not sc.is_official_domain("https://notgov.cn/x")
      and not sc.is_official_domain("https://www.fake-cninfo.com.cn/x"),
      "必须是真后缀，不是子串")


# ================================================================ 6l 判定逻辑

def run_6l(body):
    """跑真实 selfcheck.check()，取 6l 命中的 issues。"""
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                     encoding="utf-8") as f:
        f.write(body)
        p = f.name
    try:
        r = sc.check(p)
    finally:
        os.unlink(p)
    return [i for i in r["issues"] if "6l" in i[2] or "官方机构" in i[2]]


HEAD = "# 新闻午报　2026年12月5日　星期六　农历十月廿七\n\n---\n\n## 二、国内要闻\n\n"

check("6l 拦住「商务部公告」→ shanghaiinvest.com（实测真错）",
      len(run_6l(HEAD + "- **对日美韩马进口聚苯硫醚续征反倾销税5年**（来源：[商务部公告]"
                 "(https://www.shanghaiinvest.com/cn/viewfile.php?id=22087)｜发布：12月1日）\n")) >= 1)

check("6l 拦住「中国政府网·腾讯新闻」→ news.qq.com（实测真错）",
      len(run_6l(HEAD + "- **新一代通信网施工图落地**（来源：[中国政府网·腾讯新闻]"
                 "(https://news.qq.com/rain/a/20261126A08T1000)｜发布：11月26日）\n")) >= 1)

check("6l 拦住「工信部·中国经济网」→ ce.cn",
      len(run_6l(HEAD + "- **三部委明确2030年建成新一代通信网**（来源：[工信部·中国经济网]"
                 "(https://www.ce.cn/xwzx/gnsz/gdxw/202611/t20261126_3307968.shtml)｜发布：11月26日）\n")) >= 1)

check("6l 拦住「央行」→ 财联社（官方内容却引媒体）",
      len(run_6l(HEAD + "- **央行开展8000亿元3个月期买断式逆回购**（来源：[央行]"
                 "(https://www.cls.cn/detail/1234567)｜发布：12月5日）\n")) >= 1)

check("6l 放行「商务部贸易救济调查局」→ trb.mofcom.gov.cn（官方子域名）",
      len(run_6l(HEAD + "- **对日美韩马进口聚苯硫醚续征反倾销税5年**（来源：[商务部贸易救济调查局]"
                 "(https://trb.mofcom.gov.cn/myjjdc/art/2026/art_830c3917499a4c338ae335cc87784f2f.html)"
                 "｜时间：11月30日）\n")) == 0)

check("6l 放行「新华社·中国政府网」→ gov.cn",
      len(run_6l(HEAD + "- **APEC领导人非正式会议通过宣言**（来源：[新华社·中国政府网]"
                 "(https://www.gov.cn/yaowen/liebiao/202611/content_7086665.htm)｜发布：11月19日）\n")) == 0)

check("6l 放行「证监会」→ csrc.gov.cn",
      len(run_6l(HEAD + "- **证监会就内幕交易处罚规则征求意见**（来源：[证监会]"
                 "(https://www.csrc.gov.cn/csrc/c100028/c7675085/content.shtml)｜发布：12月4日）\n")) == 0)

check("6l 放行「巨潮资讯」→ static.cninfo.com.cn PDF",
      len(run_6l(HEAD + "- **招商银行中期分红拟10派10.43元**（来源：[巨潮资讯]"
                 "(https://static.cninfo.com.cn/finalpage/2026-12-05/1225709900.PDF)｜发布：12月4日）\n")) == 0)

check("6l 放行纯媒体标注（不归 6l 管）",
      len(run_6l(HEAD + "- **财新11月制造业PMI报51.6**（来源：[财联社]"
                 "(https://www.cls.cn/detail/7654321)｜发布：12月1日）\n")) == 0)

check("6l 放行「央广网」→ cnr.cn（媒体，非官方机构）",
      len(run_6l(HEAD + "- **北京拟取消共有产权房转让须满5年限制**（来源：[央广网]"
                 "(https://www.cnr.cn/rdjj/house/sl/20261204/t20261204_527892837.shtml)｜发布：12月4日）\n")) == 0)

check("6l 判 B 不判 A（可回补的规范问题，拦成 A 会让人删条目）",
      all(i[0] == "B" for i in run_6l(HEAD + "- **商务部公告2026年第62号**（来源：[商务部公告]"
                                     "(https://www.shanghaiinvest.com/cn/viewfile.php?id=22087)｜发布：12月1日）\n")))


# ================================================================ 6d 跨刊黑名单

check("AGG_URL_BLACKLIST 含实测汇编源 URL",
      "news.qq.com/rain/a/20261128A04NEF00" in "".join(sc.AGG_URL_BLACKLIST),
      "实测 26 条「陆家嘴财经早餐」共用这一个 URL")

check("is_agg_blacklisted 命中黑名单 URL",
      sc.is_agg_blacklisted("https://news.qq.com/rain/a/20261128A04NEF00"))

check("is_agg_blacklisted 命中黑名单 URL（带查询串/协议差异）",
      sc.is_agg_blacklisted("http://news.qq.com/rain/a/20261128A04NEF00?from=wx"))

check("is_agg_blacklisted 不误伤其他链接",
      not sc.is_agg_blacklisted("https://www.cls.cn/detail/1234567")
      and not sc.is_agg_blacklisted("https://news.qq.com/rain/a/20261205OTHER")
      and not sc.is_agg_blacklisted("https://finance.eastmoney.com/a/202612053948158482.html"),
      "只拦黑名单里那一条，不是拦整个 qq.com")


def run_6d(body):
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                     encoding="utf-8") as f:
        f.write(body)
        p = f.name
    try:
        r = sc.check(p)
    finally:
        os.unlink(p)
    return [i for i in r["issues"] if "汇总类来源" in i[2] or "黑名单" in i[2]]


check("6d 黑名单生效：单条引用黑名单 URL 即判 B",
      len(run_6d(HEAD + "- **央行存贷款利率规定**（来源：[陆家嘴财经早餐·腾讯新闻]"
                 "(https://news.qq.com/rain/a/20261128A04NEF00)｜发布：11月28日）\n")) >= 1,
      "这是 6d 加严的核心：跨刊单条复用此前被放行")

check("6d 黑名单不误伤正常单条引用",
      len(run_6d(HEAD + "- **美股AI产业链再遭抛售**（来源：[东方财富]"
                 "(https://finance.eastmoney.com/a/202612053948158482.html)｜发布：12月5日）\n")) == 0)

check("6d 黑名单判 B 不判 A（只加严不放宽）",
      all(i[0] == "B" for i in run_6d(
          HEAD + "- **央行存贷款利率规定**（来源：[陆家嘴财经早餐·腾讯新闻]"
          "(https://news.qq.com/rain/a/20261128A04NEF00)｜发布：11月28日）\n")))


# ================================================================ 汇总

def main():
    ok = sum(1 for _n, c, _d in CASES if c)
    print("=" * 72)
    for n, c, d in CASES:
        print("%s %s%s" % ("PASS" if c else "FAIL", n,
                           ("　｜" + d) if d else ""))
    print("=" * 72)
    print("通过 %d / %d" % (ok, len(CASES)))
    return 0 if ok == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
