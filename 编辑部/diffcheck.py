#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""diffcheck.py —— 汇编页自动差集（措施 48）

把「定稿前主动抓汇编页做差集」从一句制度要求变成一条命令。

    python diffcheck.py <成稿路径> --kind 早报
    python diffcheck.py <成稿路径> --kind 午报 --src 早餐 --src 公告
    python diffcheck.py <成稿路径> --kind 晚报 --json

【为什么需要它】
2026-12-01 至 12-04 连续四天，同型事故都是**读者贴来一条汇编页链接、
逐条差集后才发现漏采**（分别漏 9、11、5、9 条）。复盘卡连续四天写下同一个
对策——「定稿前主动抓汇编页做差集」——但没有一期落地，因为一份早餐 39 条，
人工逐条比对要十几分钟，而签发前最缺的就是时间。

【三条设计原则，都是实测逼出来的】
① **只比本刊窗口内**的汇编页。实测：12-04 早报漏的「数据港 25.08 亿定增」，
   午报与 12-03 晚报都已采——它本就不属于早报。跨刊算账会让工具天天报
   "漏采"，编辑解释一遍就懒得用了。窗口外页面进 skipped_pages，不参与差集。
② **不追求判断准确，追求判断可核**。三档输出：MISS（主体数字双缺，可信度高）、
   MAYBE（只缺一半，须人工看）、COVERED。工具不替编辑决定该不该采。
③ **未知就告警，不静默**。正文容器找不到、页面抓不到、拆不出条目，
   一律显式告警并返回非零——静默输出 0 条会让人以为"没有漏采"。

【判据是实测出来的】
写实现前拿 12-04 早餐（39 条）对 12-04 早报（49 条）试了四版：
  - 全篇词袋覆盖率：39 条**全部**判为已覆盖，假阴性到不可用。
  - 逐条对逐条：能捞出真漏采，但稿件会**合并采编**（三家公司合成一条），
    单条比对会低估覆盖。
  - 主体＋数字双缺：命中 6 条，全部核实为真漏采；但把「后量子密码升级」
    这类栏目标题当成了主体，产生假阳性。
  - 定稿：主体只认**公司/机构名**，数字只认**带单位的金额与比例**。

【硬约束】
汇编页是**线索源**，本工具给出的 MISS 只表示"稿件里没找到对应内容"，
不表示"这条该采"——是否可采仍按《章程》必采九类判断。

【2026-12-06 三处缺陷修复（v1.1）】
本期实测 `--now "2026-12-06 08:00"` 对当日刊仍报"全部汇编页落在窗口外"，
查下去是三个独立缺陷叠在一起：

  ① **窗口日期没跟 --now 走，却被用来判 --now 之外的刊**。
     `window_range()` 以 now 的日期为基准，但 `--now` 只是基准时刻，
     既不验证是否与成稿刊期一致，也不提示不一致。回查 12-01 的刊
     加 `--now "2026-12-01 08:00"` 依然全落窗口外——因为抓到的页面
     是"最新 N 页"，与新刊期差得远。
  ② **抓取深度固定 size=3**，不管窗口跨度。回查历史刊时窗口内那几页
     早在第 4 页之后，永远抓不到，于是"窗口外"是必然结果而非异常。
  ③ **`_suggest_now()` 建议的 --now 是错的**。它取窗口外页面里**最新**
     的那个时刻，可那是"最接近但现在也够不着"的页，按它跑等于把
     12-04 的汇编页拿去比 12-06 的稿——实测直接报出 45 条 MISS、2 条
     MAYBE，全是假漏采。**这个建议比不给建议更危险。**

修法：
  - 新增 `--date`，缺省从成稿标题解析刊期，与 `--now` 交叉校验，不一致即拒跑；
  - 抓取前先按窗口跨度算需要的页数（`--pages` 可覆盖），抓够即停；
  - 抓不到窗口内页面时，报"抓取深度不足"并给出**正确的** `--pages` 建议，
    同时明确写"这不是没有漏采"；
  - 彻底删掉会误导的 `_suggest_now`。
"""
import argparse
import html
import json
import os
import re
import sys
import unicodedata
from datetime import datetime, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from emfeed import (SOURCES, SRC_BY_KEY, http_get,  # noqa: E402
                    in_window, parse_dt, window_range)

VERSION = "v1.1"

# ---------------------------------------------------------------- 返回码
RC_OK = 0        # 跑通且无 MISS
RC_FETCH = 1     # 页面抓取失败、正文容器找不到、或窗口内一页没抓到
RC_USAGE = 2     # 参数错
RC_MISS = 3      # 有 MISS，签发前须逐条处理

# ---------------------------------------------------------------- 汇编源
# 只取汇编栏目（level=L）。7×24 快讯、午盘播报、政策速递是单条源，
# 逐条即事实，**没有差集价值**——它们已经在采编流程里按条走了。
DIFF_SOURCES = ["早餐", "晚间", "公告", "联播", "利好"]

# 联播集锦与晚间要闻更新在 21:00 之后，对早报/午报通常落在窗口外；
# 由 in_window 判定，不在此硬编码排除。

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

BODY_RE = re.compile(
    r'<div[^>]*class="[^"]*txtinfos[^"]*"[^>]*>(.*?)'
    r'(?=<div[^>]*class="[^"]*(?:page|share|newsInfo)|<script)', re.S)
P_RE = re.compile(r"<p[^>]*>(.*?)</p>", re.S)
STRONG_RE = re.compile(r"^\s*<(?:strong|b)\b", re.I)

# 栏目标记：【品大事】【增减持】、联播快讯（国内）——是分组标记不是条目
SECTION_RE = re.compile(r"^【[^】]{1,8}】$")
SECTION_KW = ("联播快讯", "点击查看更多", "文章来源", "今日摘要")

# 列表接口单页上限（实测 size=80 仍可返，再多意义不大）
PAGE_SIZE_MAX = 80
# 每个栏目默认最多翻多少页——只在窗口跨度大时才会用满
DEFAULT_MAX_PAGES = 30


def _text(s):
    """剥离标签并反转义实体。"""
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()


def extract_body(page_html):
    """取正文容器。**找不到返回 None**，调用方必须告警。

    静默返回空串会让调用方以为"这页没有条目"，而真相是解析失效。
    """
    if not page_html:
        return None
    m = BODY_RE.search(page_html)
    return m.group(1) if m else None


def split_items(body):
    """把汇编正文拆成独立条目。

    规则（实测三种页型）：
      - `<strong>` 开头且短（≤60 字）且不是栏目标记 → 标题，其后正文归属它
      - 其余段落：若上一条还没有正文则补给它，否则自成一条（联播短句）
    """
    if not body:
        return []
    ps = [(_text(p), bool(STRONG_RE.match(p)))
          for p in P_RE.findall(body)]
    ps = [(s, st) for s, st in ps if s]

    items = []
    for s, st in ps:
        if SECTION_RE.match(s) or any(k in s for k in SECTION_KW):
            # 栏目标记：结束当前条目分组，不自成条目
            if items and not items[-1]["detail"]:
                items.pop()
            continue
        is_head = st and len(s) <= 60
        if is_head:
            items.append({"title": s, "detail": ""})
        elif items and not items[-1]["detail"]:
            items[-1]["detail"] = s
        else:
            items.append({"title": "", "detail": s})
    return [x for x in items if x["title"] or x["detail"]]


# ---------------------------------------------------------------- 主体
# 主体只认公司/机构名，**不认栏目标题**。
# 「后量子密码升级：」「加密货币大跌：」「央行逆回购：」都是栏目名，
# 初版把它们当主体，导致稿件明明写了也报漏采。
#
# 【2026-12-04 实测】公司名形态约束必须加"动词/介词阻断"：
# 正文里的「上交所向剑桥科技(603083.SH)」，非贪婪匹配会把
# 「上交所向剑桥科技」整体当成公司名。公司名里不会有"向/拟/称/将"这类词。
_SUBJ_COLON = re.compile(r"^([一-龥A-Za-z*]{2,12}?)\s*[：:]")
_SUBJ_CODE = re.compile(r"([一-龥A-Za-z*]{2,12}?)\s*[（(]\s*(\d{6})")

# 公司名内部的阻断词——出现即说明匹配跨越了动词/介词，不是纯公司名。
# 【2026-12-04 三次踩坑】位置判断也救不了：「数据港」的"据"在第 2 位、
# 「上交所向剑桥科技」的"向"在第 4 位，两者位置规则完全相反。
# **逐字黑名单在中文里必然误伤。** 最终改为结构判据：
# 短语型误配的共同特征是**长度偏长且含多个功能词**，
# 而真公司名短且紧凑。故阻断词只在候选串长度 ≥7 时才生效。
_NAME_BLOCK = ("向", "拟", "称", "将", "在", "于", "与", "和", "及",
               "对", "为", "由", "被", "把", "让", "请", "据", "至",
               "的", "了", "是", "有", "无", "未", "已", "就", "等")
_NAME_BLOCK_MIN_LEN = 7

# 栏目标题的**动作/状态词尾**——「后量子密码升级」「加密货币大跌」
# 「央行逆回购」都以这类词结尾，公司名不会。
# 相比枚举栏目全名，词尾判据能覆盖没见过的栏目（枚举必然漏）。
_NOT_SUBJECT_TAIL = (
    "升级", "大跌", "大涨", "回应", "发布", "数据", "市场", "快讯",
    "逆回购", "就业", "农业", "航天", "科技", "智能", "密码", "货币",
    "指数", "期货", "黄金", "原油", "金属", "农产品", "人民币",
    "美元", "要闻", "速递", "一览", "集锦", "汇总", "名单",
    "早餐", "晚报", "播报", "观察", "债市", "股市", "汇市",
    "国债", "掉期", "债券", "基金", "保险", "银行", "证券",
)

# 机构名特征词——有它基本可确定是主体
_ORG_HINT = ("公司", "股份", "集团", "科技", "银行", "证券", "电子",
             "材料", "能源", "医药", "汽车", "信息", "发展", "实业",
             "控股", "重工", "装备", "光电", "生物", "化工", "锂能",
             "新材", "矿业", "电力", "地产", "传媒", "通信", "软件")


def _is_subject(cand):
    """候选词是否为公司/机构名。

    【2026-12-04 三次迭代，必须记住】
    排除规则不能用**子串包含**：初版把"数据"放进排除表，"数据港"被误杀；
    更早一版把"港""股"等单字放进去，同样误杀。
    改成整体相等后又漏了"后量子密码升级""加密货币大跌"——它们是
    「栏目名＋描述」而非纯栏目名。**白名单/黑名单枚举必然漏。**
    最终判据（不枚举栏目名）：
      ① 含机构特征词 → 是主体（数据港、银龙股份、紫金矿业）
      ② 含**动作/状态词尾** → 是栏目名（…升级、…大跌、…逆回购、…回应）
      ③ 其余按主体处理
    """
    if not cand:
        return False
    # 阻断词只在候选串较长时生效：真公司名短而紧凑（2—6 字），
    # 短语型误配（「上交所向剑桥科技」）必然偏长。
    # 【实测教训】逐字黑名单在中文里必然误伤——「数据港」的"据"在第 2 位，
    # 「上交所向剑桥科技」的"向"在第 4 位，位置规则完全相反。
    if len(cand) >= _NAME_BLOCK_MIN_LEN and \
       any(k in cand for k in _NAME_BLOCK):
        return False
    if any(k in cand for k in _ORG_HINT):
        return True
    return not cand.endswith(_NOT_SUBJECT_TAIL)


def subjects(s):
    """提取条目主体（公司/机构名）。

    股票代码**不作为独立主体**：实测稿件正文普遍只写公司名不写代码，
    把代码算进主体会让"稿中有公司名但没写代码"的已采条目误报为漏采。
    """
    if not s:
        return []
    s = unicodedata.normalize("NFKC", s)
    out = []
    m = _SUBJ_COLON.match(s)
    if m and _is_subject(m.group(1)):
        out.append(m.group(1))
    for nm, _code in _SUBJ_CODE.findall(s):
        if _is_subject(nm):
            out.append(nm)
    return [x for x in dict.fromkeys(out) if len(x) >= 2]


# ---------------------------------------------------------------- 数字
# 只认**带单位**的金额与比例。裸日期（12月3日）、股票代码（603881）
# 都不是可用于比对的特征——初版把日期算进去，结果 12 月的条目全"命中"。
_NUM_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*"
    r"(亿元|万元|亿美元|万元/吨|美元/吨|美元/盎司|元/股|元/吨|"
    r"%|个基点|个百分点|万股|亿股|万吨|万辆|亿千瓦|吉瓦|吨)")
_NUM_UNIT_TRIM = ("美元/吨", "美元/盎司", "元/股", "元/吨", "万元/吨")


def keynums(s):
    """提取关键数字（带单位）。"""
    if not s:
        return []
    s = unicodedata.normalize("NFKC", s)
    out = []
    for m in _NUM_RE.finditer(s):
        val, unit = m.group(1), m.group(2)
        out.append(val + unit)
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------- 稿件
_ITEM_RE = re.compile(r"^\s*(?:-|\d+\.)\s+\*\*")


def draft_items(md):
    """从成稿拆出条目正文（速览与正文节都收）。"""
    if not md:
        return []
    out = []
    for blk in re.split(r"^## ", md, flags=re.M)[1:]:
        for ln in blk.split("\n"):
            if _ITEM_RE.match(ln):
                out.append(ln.strip())
    return out


def draft_date(md):
    """从成稿标题解析刊期。

    【2026-12-06 新增】`--now` 只给时刻不给日期校验，回查历史刊时
    极易把基准日设错。标题第一行的「YYYY年M月D日」是唯一权威来源，
    解析出来与 --now 交叉验证，不一致直接拒跑。
    """
    if not md:
        return None
    head = md.split("\n", 1)[0]
    m = re.search(r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日", head)
    if not m:
        return None
    try:
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _norm(s):
    s = unicodedata.normalize("NFKC", s)
    return re.sub(r"[^一-龥A-Za-z0-9%.]", "", s).lower()


def _bigrams(s):
    s = _norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) > 1 else set()


# ---------------------------------------------------------------- 判定
# 二元组覆盖率仅作**兜底**：主体与数字都命中时，若正文高度重合也判已覆盖。
# 阈值取 0.30——实测 12-04 早餐对早报，真漏采条目覆盖率均低于 0.20。
COV_FLOOR = 0.30


def judge(item, drafts):
    """判定单条汇编条目在稿件中的覆盖情况。

    返回 dict：level ∈ {MISS, MAYBE, COVERED}，并给出缺的主体与数字，
    便于编辑一眼核实——**工具不替人下结论**。
    """
    probe = (item.get("title", "") + " " + item.get("detail", "")[:160]).strip()
    subs = subjects(probe)
    nums = keynums(probe)

    joined = "\n".join(drafts)
    jn = unicodedata.normalize("NFKC", joined)

    hit_s = [x for x in subs if x in jn]
    hit_n = [x for x in nums if x in jn]
    miss_s = [x for x in subs if x not in jn]
    miss_n = [x for x in nums if x not in jn]

    # 二元组兜底：逐条比，取最高覆盖率
    bg = _bigrams(probe)
    best = 0.0
    if bg:
        for d in drafts:
            db = _bigrams(d)
            if db:
                best = max(best, len(bg & db) / len(bg))

    # 判定顺序：先看"是否明确已覆盖"，再看"是否明确缺"。
    # 【实测教训】初版先判 MISS，导致主体数字全命中时仍落到 MAYBE——
    # 顺序错了，全命中必须最先返回 COVERED。
    if not miss_s and not miss_n:
        level = "COVERED"
    elif subs and miss_s and nums and miss_n:
        # 主体与数字双缺：可信度最高的一档
        level = "MISS"
    elif subs and miss_s and not nums:
        # 有主体无数字（概念性消息）：看正文重合度
        level = "MISS" if best < COV_FLOOR else "COVERED"
    elif not subs and nums and miss_n and len(miss_n) >= 2:
        # 无主体但多个数字都缺：可能是纯数据类条目
        level = "MAYBE"
    else:
        # 只缺一半（主体在数字缺，或数字在主体缺）：须人工看
        level = "MAYBE"

    return {
        "level": level,
        "title": item.get("title", "") or item.get("detail", "")[:60],
        "detail": item.get("detail", "")[:200],
        "subjects": subs,
        "nums": nums,
        "miss_subjects": miss_s,
        "miss_nums": miss_n,
        "cover": round(best, 3),
    }


# ---------------------------------------------------------------- 差集
def diff(pages, drafts, kind, now=None):
    """对一组汇编页与稿件做差集。

    pages: [{"src","src_name","time","url","items"}]
    drafts: 成稿条目文本列表
    """
    now = now or datetime.now()
    miss, maybe, covered, skipped = [], [], [], []

    for pg in pages:
        dt = parse_dt(pg.get("time", ""))
        if dt is None or not in_window(dt, kind, now=now):
            skipped.append({"src": pg.get("src_name", ""),
                            "time": pg.get("time", ""),
                            "url": pg.get("url", ""),
                            "n": len(pg.get("items") or [])})
            continue
        for it in pg.get("items") or []:
            r = judge(it, drafts)
            r["src"] = pg.get("src_name", "")
            r["src_time"] = pg.get("time", "")
            r["src_url"] = pg.get("url", "")
            if r["level"] == "MISS":
                miss.append(r)
            elif r["level"] == "MAYBE":
                maybe.append(r)
            else:
                covered.append(r)

    return {"miss": miss, "maybe": maybe, "covered": covered,
            "skipped_pages": skipped}


# ---------------------------------------------------------------- 抓取
def _pages_needed(kind, now, src_def):
    """估算该源需要回溯多少页才能覆盖到窗口起点。

    【2026-12-06 修复的核心】原实现固定 size=3，与窗口完全无关。
    早报窗口只有 14 小时、各汇编源每日一期，3 页够看"这两天的刊"；
    但列表接口返的是**从真实今天往回数 N 页**——
    回查 12-01 的刊时（真实今天 12-06），窗口起点 11-30 距今 6 天，
    窗口内那几页早在第 7、8 页之后，3 页必定抓不到。
    于是"全部落在窗口外"是抓取深度不足的必然结果，不是窗口算错。

    正确算法：真实今天 与 窗口起点 相隔几天，就要几页，再留 2 页余量。
    用真实今天而非 --now，是因为列表接口的"第一页"永远是真实最新一页。
    """
    win_start, _ = window_range(kind, now)
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    gap_days = max((today - win_start.replace(
        hour=0, minute=0, second=0, microsecond=0)).days, 0)
    need = gap_days + 2
    return max(3, min(need, DEFAULT_MAX_PAGES))


def fetch_page(src, size=None, kind="早报", now=None,
               max_pages=None, want_window=True):
    """取该汇编源的最新若干页正文并拆条。

    【2026-12-06 改造】原签名 fetch_page(src, size=3) 与窗口宽度无关。
    现在：
      - kind/now 给出，则按窗口跨度自动算页数（除非显式给 size/max_pages）
      - want_window=True 时，一旦抓到的页面已早于窗口起点就停，不空翻
    返回 (pages, err)。err 非空表示失败，**调用方必须告警**。
    """
    src_def = SRC_BY_KEY.get(src)
    if not src_def:
        return None, "未知源 %s" % src

    if size is None:
        size = max_pages if max_pages else _pages_needed(kind, now, src_def)

    lst = []
    try:
        from emfeed import fetch_column
        lst = fetch_column(src_def, size=min(size, PAGE_SIZE_MAX))
    except Exception as e:                       # noqa: BLE001
        return None, "%s 列表取失败：%s" % (src_def["name"], e)
    if not lst:
        return None, "%s 列表为空" % src_def["name"]

    win_start, _win_end = window_range(kind, now) if (now and kind) else (None, None)
    # 按时间倒序返回；一旦当前页早于窗口起点，后面只会更早，可停
    if win_start is not None:
        lst = [it for it in lst if parse_dt(it.get("time", "")) is None
               or parse_dt(it.get("time", "")) >= win_start]

    pages = []
    for it in lst:
        url = it.get("url", "")
        try:
            raw = http_get(url, referer="https://finance.eastmoney.com/", timeout=30)
        except Exception as e:                   # noqa: BLE001
            return pages or None, "%s 正文取失败：%s" % (src_def["name"], e)
        body = extract_body(raw)
        if body is None:
            return pages or None, "%s 正文容器未找到（页面结构可能已变）" % src_def["name"]
        items = split_items(body)
        if not items:
            return pages or None, "%s 正文拆不出条目（页面结构可能已变）" % src_def["name"]
        pages.append({
            "src": src, "src_name": src_def["name"],
            "time": it.get("time", ""), "url": url, "items": items,
        })

    if want_window and not pages:
        return [], None      # 不是错误：该源在本次窗口内确实没有新页
    return pages, None


def _src_interval_hint(src, kind, now):
    """给某个源算一个够用的页数建议，用于告警文案。"""
    d = SRC_BY_KEY.get(src) or {}
    return _pages_needed(kind, now, d)


# ---------------------------------------------------------------- 输出
def render(rep, kind, drafts_n, show_all=False):
    print("汇编页差集  diffcheck.py %s" % VERSION)
    print("刊别：%s　｜　稿件条目：%d 条" % (kind, drafts_n))
    sp = rep["skipped_pages"]
    if sp:
        print("\n窗口外页面（不参与差集）：%d 份" % len(sp))
        for p in sp:
            print("  · %s %s（%d 条）" % (p["src"], p["time"], p["n"]))

    miss = rep["miss"]
    print("\n■ 疑似漏采：%d 条（主体与数字在稿中均未出现）" % len(miss))
    for i, r in enumerate(miss, 1):
        head = r["title"][:66]
        print("  %2d. %s" % (i, head))
        # 正文与标题开头重复时不重复打印
        d = r["detail"][:110]
        if d and not head.startswith(d[:20]) and not d.startswith(head[:20]):
            print("      %s" % d)
        print("      缺主体：%s　缺数字：%s"
              % ("、".join(r["miss_subjects"][:4]) or "—",
                 "、".join(r["miss_nums"][:4]) or "—"))
        print("      [%s %s] %s" % (r["src"], r["src_time"], r["src_url"]))

    mb = rep["maybe"]
    print("\n■ 需人工核：%d 条（只缺一半，或主体为栏目名）" % len(mb))
    for i, r in enumerate(mb, 1):
        print("  %2d. %s" % (i, r["title"][:66]))
        print("      缺主体：%s　缺数字：%s　重合 %.2f"
              % ("、".join(r["miss_subjects"][:3]) or "—",
                 "、".join(r["miss_nums"][:3]) or "—", r["cover"]))

    print("\n已覆盖：%d 条" % len(rep["covered"]))
    if show_all:
        for r in rep["covered"]:
            print("  · %s" % r["title"][:66])

    print("\n【说明】MISS 只表示「稿件里没找到对应内容」，**不等于该采**——"
          "是否可采仍按《章程》必采九类判断。汇编页是线索源。")
    if miss:
        print("返回码 %d：有疑似漏采，签发前须逐条看过。" % RC_MISS)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="汇编页自动差集：抓当日汇编页，逐条与成稿比对并列出差集")
    ap.add_argument("draft", help="成稿绝对路径")
    ap.add_argument("--kind", required=True, choices=["早报", "午报", "晚报"])
    ap.add_argument("--src", action="append", default=[],
                    help="只看指定源（可重复）；默认扫五个汇编栏目")
    ap.add_argument("--json", action="store_true", help="机器可读输出")
    ap.add_argument("--all", action="store_true", help="连已覆盖条目一并列出")
    ap.add_argument("--now", default="",
                    help="指定基准时刻（YYYY-MM-DD HH:MM），默认当前时刻")
    ap.add_argument("--date", default="",
                    help="刊期（YYYY-MM-DD）；缺省从成稿标题解析。"
                         "与 --now 的日期不一致时拒跑")
    ap.add_argument("--pages", type=int, default=0,
                    help="每个源最多回溯多少页（默认按「真实今天距窗口起点天数」"
                         "自动估算，上限 %d）" % DEFAULT_MAX_PAGES)
    args = ap.parse_args(argv)

    if not os.path.isfile(args.draft):
        print("成稿不存在：%s" % args.draft)
        return RC_USAGE
    md = open(args.draft, encoding="utf-8").read()
    drafts = draft_items(md)
    if not drafts:
        print("成稿里没解析出条目（格式可能不对）：%s" % args.draft)
        return RC_USAGE

    # ---------- 刊期与基准时刻的一致性校验（新增） ----------
    # 【2026-12-06】--now 只给时刻，不给日期校验；回查历史刊时若基准日
    # 设错，窗口会整体平移，抓到的页与被比的稿分属不同刊期，
    # 结果是几百条假漏采。以成稿标题为准，冲突即拒跑。
    d_date = draft_date(md)
    if args.date:
        # 【2026-12-06】parse_dt 只认到分钟，纯日期 "YYYY-MM-DD" 会返回 None，
        # 而 --date 的自然用法就是纯日期。此处单独解析。
        picked = parse_dt(args.date) or parse_dt(args.date.strip() + " 00:00")
        if picked is None:
            print("--date 格式应为 YYYY-MM-DD，收到：%s" % args.date)
            return RC_USAGE
        if d_date and picked.date() != d_date.date():
            print("✗ --date %s 与成稿标题刊期 %s 不一致，拒绝执行。"
                  % (picked.date(), d_date.date()))
            return RC_USAGE
        d_date = picked

    now = None
    if args.now:
        now = parse_dt(args.now)
        if now is None:
            print("--now 格式应为 YYYY-MM-DD HH:MM，收到：%s" % args.now)
            return RC_USAGE
        if d_date and now.date() != d_date.date():
            print("✗ --now %s 的日期与成稿刊期 %s 不一致，拒绝执行。"
                  % (now.date(), d_date.date()))
            print("  回查历史刊应把 --now 设在该刊当日，例：--now \"%s %s\""
                  % (d_date.date(), {"早报": "08:00", "午报": "12:30",
                                     "晚报": "21:00"}[args.kind]))
            return RC_USAGE

    if now is None:
        if d_date:
            # 无 --now 但有刊期：把基准时刻补到该刊的签发时刻
            now = d_date.replace(hour=int({"早报": 8, "午报": 12,
                                           "晚报": 21}[args.kind]),
                                 minute={"早报": 0, "午报": 30, "晚报": 0}[args.kind])
        else:
            now = datetime.now()

    srcs = args.src or DIFF_SOURCES
    pages, errs = [], []
    for s in srcs:
        got, err = fetch_page(s, size=args.pages or None,
                              kind=args.kind, now=now)
        if err:
            errs.append(err)
            continue
        pages.extend(got or [])

    if errs:
        print("⚠ 取页失败 %d 项，结果不完整，不得据此断言「没有漏采」："
              % len(errs))
        for e in errs:
            print("  · %s" % e)
        if not pages:
            return RC_FETCH

    rep = diff(pages, drafts, args.kind, now=now)

    # 【静默失败防线】一页都没落在窗口内 = 差集一条没跑。
    # 【2026-12-06 改写】原文案只会说"请加 --now"，而 --now 已给对时
    # 这句话毫无用处——真正的原因是抓取深度不够（原实现固定 3 页）。
    # 现在分开报：抓取深度不足 vs 该源本窗口确实无新页。
    if pages and not rep["miss"] and not rep["maybe"] \
       and not rep["covered"] and rep["skipped_pages"]:
        win_start, win_end = window_range(args.kind, now)
        print("⚠ 抓到 %d 份汇编页，但一页都没落在本刊窗口内，差集一条未跑。"
              % len(pages))
        print("  本刊窗口：%s — %s" % (win_start.strftime("%m-%d %H:%M"),
                                       win_end.strftime("%m-%d %H:%M")))
        latest = max((p.get("time", "") for p in rep["skipped_pages"]
                      if p.get("time")), default="")
        if latest:
            print("  抓到的最新一页：%s（落在窗口外）" % latest)
        print("  这不是「没有漏采」，是基准时刻与抓取范围对不上。逐源建议：")
        for s in srcs:
            n = _src_interval_hint(s, args.kind, now)
            print("    · %s 需回溯约 %d 页　--pages %d"
                  % (SRC_BY_KEY.get(s, {}).get("name", s), n, n))
        return RC_FETCH

    if not pages:
        # 所有源在本窗口内都没有新页：可能是非交易日，也可能是源未更新。
        # 显式说明，不伪装成"已核对完毕"。
        win_start, win_end = window_range(args.kind, now)
        print("⚠ 本次窗口内五个汇编栏目均无新页（%s — %s）。"
              % (win_start.strftime("%m-%d %H:%M"),
                 win_end.strftime("%m-%d %H:%M")))
        # 【2026-12-06 新增】周末/节假日东财汇编栏目确实停更，
        # 此时"窗口内无新页"是客观事实，但差集能力是真的为零。
        # 必须把话说到底：换成什么手段补上，而不是让人以为核对过了。
        newest = max((p.get("time", "") for p in rep["skipped_pages"]
                      if p.get("time")), default="")
        if newest:
            print("  最新一期汇编页为 %s，其后未更新。" % newest)
        span_days = (win_end - win_start).days
        weekend_hit = win_end.weekday() >= 5 or span_days >= 1
        if weekend_hit:
            print("  本期为周末刊，东财早餐／晚报／公告速递／联播集锦／利好一览"
                  "在周末停更，汇编页差集**本期不可用**。")
        print("  **这不等于「没有漏采」**——差集没有真正执行。")
        print("  改用替代动作：①对照央视新闻／新华网当日早间要闻页；"
              "②巨潮公告（cnfeed.py）已单独覆盖公告类；"
              "③把本条写进复盘卡以免下期误判为「已核对」。")
        return RC_FETCH

    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        render(rep, args.kind, len(drafts), show_all=args.all)

    if errs:
        return RC_FETCH
    return RC_MISS if rep["miss"] else RC_OK


if __name__ == "__main__":
    sys.exit(main())