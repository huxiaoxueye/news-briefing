#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""措施 48 专项自检：汇编页自动差集（diffcheck）

锁五件事，任何一件退化都必须让本测试失败：
  ① 拆条：汇编正文页必须拆成独立条目，而不是整页当成一条
  ② 判据：主体/数字/二元组三层覆盖，缺主体且缺数字才算「疑似漏采」
  ③ 窗口：只比本刊窗口内的汇编页，不跨刊算账
  ④ 合并采编：稿件一条覆盖汇编多条时不得误报漏采
  ⑤ 未知页不得静默返回 0 条

【为什么这个测试必须存在】
2026-12-01 至 12-04 连续四天，同型事故都是**读者贴来一条汇编页链接、
逐条差集后才发现漏采**（分别漏 9、11、5、9 条）。复盘卡连续四天写下同一个
对策——「定稿前主动抓汇编页做差集」——但**没有一期落地**，因为对策只躺在
文档里，人工逐条比对一份早餐 39 条要十几分钟。
所以本工具的目标不是"更聪明地判断"，而是**把这个动作降到一条命令**。

【判据是实测出来的，不是拍脑袋】
写实现前先拿 12-04 早餐（39 条）对 12-04 早报（49 条）实测了四版判据：
  - 全篇词袋覆盖率：39 条**全部**判为已覆盖 —— 假阴性到不可用。
    原因是整篇稿件的二元组集合太大，任何条目的常用词都能命中。
  - 逐条对逐条：可信，能捞出真漏采，但**稿件会合并采编**
    （山石网科＋嘉环科技＋神州数码合成一条「集中提示概念风险」），
    单条比对会低估覆盖，把已采的误报成漏采。
  - 主体＋数字双缺：命中 6 条，全部核实为**真漏采**
    （数据港 25.08 亿定增、欧债、美债、国际金属、国际农产品、国际原油），
    但 MAYBE 里混入了「后量子密码升级」这类**栏目标题当主体**的假阳性。
  - 最终方案：主体只认**公司/机构名**（排除栏目标题），数字只认带单位的
    金额与比例，二元组仅作同一条内的兜底。

【一个必须记住的窗口判据】
实测发现：12-04 早报漏的「数据港 25.08 亿定增」，**午报与 12-03 晚报都已采**。
它落在午报/晚报窗口，不属于早报。若跨刊算账，早报会一直报"漏采"，
编辑就得每次人工解释一遍——工具噪音会让人放弃使用。
故差集**只比本刊窗口内**的汇编页，窗口外的一律不报。

【本测试的判据来源】
全部直接引用 diffcheck 的模块级常量与函数，不在测试内重写一份判据。
（draftcheck 与 test_emfeed42 两次踩过"测试自己抄一份判据"的坑。）
"""
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import diffcheck as dc  # noqa: E402

PASS = FAIL = 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  ✓ %s" % name)
    else:
        FAIL += 1
        print("  ✗ %s  %s" % (name, detail))


# ---------------------------------------------------------------- ① 拆条
# 早餐正文：strong 小标题 + 其后正文段
BREAKFAST = (
    '<div class="txtinfos">'
    '<p><strong>央行逆回购：</strong></p>'
    '<p>央行公告，将开展8000亿元买断式逆回购操作。</p>'
    '<p><strong>商业航天：</strong></p>'
    '<p>亚马逊与蓝色起源签署120次发射合同。</p>'
    '<p>点击查看更多上市公司重大公告&gt;&gt;</p>'
    '</div>'
)
items = dc.split_items(BREAKFAST)
check("拆条：2 个小标题各成一条",
      len([x for x in items if x["title"]]) == 2,
      "实得 %d" % len([x for x in items if x["title"]]))
check("拆条：标题与正文配对",
      items[0]["title"].startswith("央行逆回购")
      and "8000亿元" in items[0]["detail"],
      str(items[0]))
check("拆条：正文归属标题而非自成一条",
      not any("8000亿元" in x["title"] for x in items))
check("拆条：剥离 HTML 标签",
      not any("<" in x["title"] or "<" in x["detail"] for x in items))
check("拆条：实体反转义",
      all("&gt;" not in (x["title"] + x["detail"]) for x in items))

# 公告页：strong 是标题，正文紧随
ANN = (
    '<div class="txtinfos">'
    '<p>沪深两市多家上市公司12月3日晚间发布公司公告。</p>'
    '<p><strong>【品大事】</strong></p>'
    '<p><strong>数据港：拟定增募资不超25.08亿元</strong></p>'
    '<p>数据港(603881)12月3日披露定增预案，拟募资不超25.08亿元。</p>'
    '<p><strong>银龙股份：拟定增募资不超6亿元</strong></p>'
    '<p>银龙股份(603969)12月3日披露定增预案。</p>'
    '</div>'
)
ait = dc.split_items(ANN)
check("拆条：栏目标记【品大事】不计入条目",
      not any(x["title"].startswith("【品大事】") for x in ait),
      str([x["title"] for x in ait]))
check("拆条：公告页两条独立",
      len([x for x in ait if x["title"]]) == 2,
      str([x["title"] for x in ait]))

# 联播页：短句成条，无 strong 包裹的也要收
TV = (
    '<div class="txtinfos">'
    '<p>习近平主席复信"读懂中国之友"引发与会嘉宾热烈反响。</p>'
    '<p>中央军委印发《关于加强和改进选人用人工作的若干措施》。</p>'
    '<p><strong>联播快讯（国内）</strong></p>'
    '<p>今年1—10月我国软件业务收入同比增长8.1%</p>'
    '</div>'
)
tit = dc.split_items(TV)
check("拆条：无 strong 的短句也成条",
      sum(1 for x in tit if x["title"] or x["detail"]) >= 3,
      str(tit))
check("拆条：栏目标记「联播快讯（国内）」被排除",
      not any("联播快讯" in x["title"] for x in tit),
      str([x["title"] for x in tit]))

# 空页不得静默
check("拆条：空正文返回空列表而非报错",
      dc.split_items("") == [])
# 【必须用 is None，不能用 == falsy】2026-12-04 负向验证实测：
# 把 `return m.group(1) if m else None` 改成返回空串，测试**没有失败**——
# 因为断言写成 `== None` 会被空串骗过（空串 == None 为 False，但若写成
# `not dc.extract_body(...)` 则空串也通过）。空串会让上层以为"这页没条目"，
# 而真相是解析失效——这是最危险的静默失败。
check("拆条：找不到容器时返回 None 而非空串（须告警）",
      dc.extract_body("<html><body>无正文</body></html>") is None,
      repr(dc.extract_body("<html><body>无正文</body></html>")))
check("拆条：空串输入也返回 None（不得当空列表）",
      dc.extract_body("") is None, repr(dc.extract_body("")))

# ---------------------------------------------------------------- ② 主体提取
check("主体：识别「公司名：」前缀",
      "数据港" in dc.subjects("数据港：拟定增募资不超25.08亿元"))
check("主体：识别「公司名(代码)」",
      "银龙股份" in dc.subjects("银龙股份(603969)12月3日披露定增预案"))
# 【实测教训】股票代码**不作为独立主体**：稿件正文普遍只写公司名不写代码，
# 把代码算进主体会让"稿中有公司名但没写代码"的已采条目误报为漏采。
check("主体：股票代码不作为独立主体",
      "603969" not in dc.subjects("银龙股份(603969)12月3日披露定增预案"),
      str(dc.subjects("银龙股份(603969)12月3日披露定增预案")))
# 上一轮白名单枚举漏掉过的两家，必须现在能识别
check("主体：紫金矿业（后缀白名单曾漏掉）",
      "紫金矿业" in dc.subjects("紫金矿业：拟回购股份"))
check("主体：中航光电（后缀白名单曾漏掉）",
      "中航光电" in dc.subjects("中航光电：披露事项"))
check("主体：栏目标题不算主体",
      not dc.subjects("后量子密码升级："),
      str(dc.subjects("后量子密码升级：")))
check("主体：「加密货币大跌」不算主体",
      not dc.subjects("加密货币大跌："),
      str(dc.subjects("加密货币大跌：")))
check("主体：「央行逆回购」不算主体（货币政策栏目）",
      not dc.subjects("央行逆回购："),
      str(dc.subjects("央行逆回购：")))
check("主体：纯正文无冒号不产出主体",
      dc.subjects("今年1—10月我国软件业务收入同比增长8.1%") == [])
check("主体：排除过长前缀（不是公司名）",
      not any(len(x) > 12 for x in dc.subjects("这是一段很长的前缀不是公司名：后面是正文")))

# 【三次踩坑锁死】主体判据在中文里极易误伤，必须逐条锁住：
#  ① 子串黑名单把「数据港」当栏目名（"数据"）
#  ② 单字黑名单把「数据港」当栏目名（"港"）
#  ③ 阻断词位置判断把「数据港」当短语（"据"在第 2 位）
# 同时「上交所向剑桥科技」这类短语型误配必须被排除。
check("踩坑①：数据港不被「数据」子串误杀",
      "数据港" in dc.subjects("数据港：拟定增募资"), str(dc.subjects("数据港：拟定增募资")))
check("踩坑②③：数据港不被单字/阻断词误杀",
      "数据港" in dc.subjects("数据港(603881)披露定增预案"),
      str(dc.subjects("数据港(603881)披露定增预案")))
check("踩坑：短语型误配被排除",
      "上交所向剑桥科技" not in dc.subjects("剑桥科技：上交所向剑桥科技(603083.SH)下发问询函"),
      str(dc.subjects("剑桥科技：上交所向剑桥科技(603083.SH)下发问询函")))
check("踩坑：短语排除不伤及真正的公司名",
      "剑桥科技" in dc.subjects("剑桥科技：上交所向剑桥科技(603083.SH)下发问询函"),
      str(dc.subjects("剑桥科技：上交所向剑桥科技(603083.SH)下发问询函")))

# ---------------------------------------------------------------- ③ 数字提取
check("数字：识别金额",
      "25.08亿元" in dc.keynums("拟募资不超25.08亿元"))
check("数字：识别百分比",
      "8.1%" in dc.keynums("同比增长8.1%"))
check("数字：识别基点",
      "2.9个基点" in dc.keynums("收益率涨2.9个基点"))
check("数字：识别美元/吨",
      "12424美元/吨" in dc.keynums("LME期铜报12424美元/吨"))
check("数字：裸日期不算关键数字",
      not dc.keynums("12月3日发布，2026年12月4日复牌"),
      str(dc.keynums("12月3日发布，2026年12月4日复牌")))
check("数字：股票代码不算关键数字",
      not dc.keynums("数据港(603881)披露预案"),
      str(dc.keynums("数据港(603881)披露预案")))
check("数字：去重",
      len(dc.keynums("25.08亿元和25.08亿元")) == 1)

# ---------------------------------------------------------------- ④ 覆盖判定
# 稿件里已有该公司与数字 → 已覆盖
probe = {"title": "数据港：拟定增募资不超25.08亿元",
         "detail": "数据港(603881)拟募资不超25.08亿元。"}
draft = "- **数据港拟定增募资不超25.08亿元**：投向智算中心。（来源：[上证报](http://x)｜发布：12月4日）"
r = dc.judge(probe, [draft])
check("判定：主体与数字都在稿中 → 已覆盖",
      r["level"] == "COVERED", str(r))

# 主体数字双缺 → 疑似漏采
r2 = dc.judge(probe, ["- **服务贸易增长8.7%**：商务部数据。（来源：[x](http://x)｜发布：12月4日）"])
check("判定：主体数字双缺 → 疑似漏采",
      r2["level"] == "MISS", str(r2))
check("判定：漏采须给出缺的主体",
      "数据港" in r2["miss_subjects"], str(r2))
check("判定：漏采须给出缺的数字",
      "25.08亿元" in r2["miss_nums"], str(r2))

# 主体在但数字缺 → 需核（可能只写了结论没写金额）
r3 = dc.judge(probe, ["- **数据港拟定增**：投向智算中心。（来源：[x](http://x)｜发布：12月4日）"])
check("判定：主体在数字缺 → 需人工核",
      r3["level"] == "MAYBE", str(r3))

# 数字在但主体缺 → 需核（可能是别的公司同金额）
r4 = dc.judge(probe, ["- **某公司募资25.08亿元**：（来源：[x](http://x)｜发布：12月4日）"])
check("判定：数字在主体缺 → 需人工核",
      r4["level"] == "MAYBE", str(r4))

# ---------------------------------------------------------------- ⑤ 合并采编
# 稿件把三家公司的澄清合并成一条，汇编页里三家各占一条 → 不得报漏采
merged = ("- **【澄清】山石网科、嘉环科技、神州数码集中提示概念风险**："
          "山石网科称抗量子密码未形成收入；嘉环科技称昇腾生态先锋中心不直接带来收入；"
          "神州数码称未开展国产芯片设计。（来源：[上证报](http://x)｜发布：12月4日）")
for nm in ["山石网科", "嘉环科技", "神州数码"]:
    p = {"title": "%s：提示概念风险" % nm, "detail": "%s发布异动公告称相关业务未形成收入。" % nm}
    rr = dc.judge(p, [merged])
    check("合并采编：%s 在合并条目中 → 不报漏采" % nm,
          rr["level"] != "MISS", str(rr))

# ---------------------------------------------------------------- ⑥ 窗口
# 汇编页时间在窗口外 → 不参与差集
check("窗口：本刊窗口判定引用 emfeed 同源函数",
      dc.in_window is not None and callable(dc.in_window))
from datetime import datetime  # noqa: E402
t_out = datetime(2026, 12, 3, 6, 0)      # 12-03 早餐，不在 12-04 早报窗口
t_in = datetime(2026, 12, 4, 6, 0)       # 12-04 早餐，在窗口内
check("窗口：12-04 06:00 早餐在 12-04 早报窗口内",
      dc.in_window(t_in, "早报", now=datetime(2026, 12, 4, 7, 30)))
check("窗口：12-03 06:00 早餐不在 12-04 早报窗口内",
      not dc.in_window(t_out, "早报", now=datetime(2026, 12, 4, 7, 30)))

# ---------------------------------------------------------------- ⑦ 差集汇总
pages = [
    {"src": "早餐", "src_name": "东方财富财经早餐",
     "time": "2026-12-04 06:00:33",
     "url": "http://finance.eastmoney.com/a/x.html",
     "items": [probe,
               {"title": "银龙股份：拟定增募资不超6亿元", "detail": "银龙股份(603969)拟募资6亿元。"}]},
]
drafts = [draft]
rep = dc.diff(pages, drafts, kind="早报", now=datetime(2026, 12, 4, 7, 30))
check("差集：返回结构含三档",
      all(k in rep for k in ("miss", "maybe", "covered")))
# 数据港在稿中（draft 已含），银龙股份不在 → 恰好一条 MISS
check("差集：已覆盖的不进疑似漏采",
      all("数据港" not in r["title"] for r in rep["miss"]),
      str(rep["miss"]))
check("差集：真缺的那条被捞出",
      len(rep["miss"]) == 1 and "银龙股份" in rep["miss"][0]["title"],
      str([r["title"] for r in rep["miss"]]))
check("差集：窗口外页面被排除",
      len(rep["skipped_pages"]) == 0)

# 窗口外页面
pages_out = [dict(pages[0], time="2026-12-03 06:00:33")]
rep2 = dc.diff(pages_out, drafts, kind="早报", now=datetime(2026, 12, 4, 7, 30))
check("差集：窗口外页面不进差集",
      len(rep2["miss"]) == 0 and len(rep2["maybe"]) == 0
      and len(rep2["skipped_pages"]) == 1, str(rep2))

# ---------------------------------------------------------------- ⑧ 返回码
check("返回码：常量齐备",
      dc.RC_OK == 0 and dc.RC_USAGE == 2
      and dc.RC_FETCH == 1 and dc.RC_MISS == 3)

# 【静默失败防线，2026-12-04 实测发现】
# 用当前时刻查历史刊时，全部页面落在窗口外，差集一条未跑，
# 而输出与「真的没有漏采」长得一模一样——必须显式报错。
#
# 【2026-12-06 改写】原用例断言 `_suggest_now()` 返回窗口外页面里**最新**
# 的时刻。这个建议本身就是错的：回查 12-01 的刊却把 --now 设到 12-03，
# 窗口平移后 12-03 的页面会被当作"本刊窗口内"，拿 12-03 的汇编页
# 比 12-01 的稿——实测直接报出 45 条 MISS 全是假漏采。
# **错的建议比不给建议更危险**，该函数已删除。
# 现在改为断言「刊期一致性守卫」：--now 日期与成稿标题刊期不符必须拒跑。
import io as _io
from contextlib import redirect_stdout as _redir

_draft_0101 = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "05_归档", "2026-12", "新闻早报_2026-12-01.md")
if os.path.isfile(_draft_0101):
    _buf = _io.StringIO()
    with _redir(_buf):
        _rc = dc.main([_draft_0101, "--kind", "早报", "--now", "2026-12-03 08:00"])
    _out = _buf.getvalue()
    check("防线：--now 日期与刊期不符必须拒跑",
          _rc == dc.RC_USAGE and "不一致" in _out, "_rc=%s out=%s" % (_rc, _out[:120]))
    check("防线：拒跑时不得给出误导性 --now 建议",
          "2026-12-03 19:32" not in _out, _out[:200])
else:
    check("防线：--now 日期与刊期不符必须拒跑", False, "缺样本稿 " + _draft_0101)

check("防线：_suggest_now 误导函数已移除",
      not hasattr(dc, "_suggest_now"), "仍存在 _suggest_now")

# 【2026-12-06 新增】抓取深度：回查历史刊必须按真实今天距窗口起点的天数估页数，
# 原实现固定 3 页，窗口内页面早被甩到第 4 页之后，永远抓不到。
check("抓取深度：回查 6 天前的刊需回溯 ≥ 6 页",
      dc._pages_needed("早报", datetime(2026, 12, 1, 8, 0),
                       {"when": "每交易日 06:00"}) >= 6,
      str(dc._pages_needed("早报", datetime(2026, 12, 1, 8, 0),
                           {"when": "每交易日 06:00"})))
check("抓取深度：当日刊不必翻太多（≥3 页且 ≤ 5 页）",
      3 <= dc._pages_needed("早报", datetime.now(), {"when": "每交易日 06:00"}) <= 5,
      str(dc._pages_needed("早报", datetime.now(), {"when": "每交易日 06:00"})))
check("抓取深度：有硬上限，不无界翻页",
      dc._pages_needed("早报", datetime(2020, 1, 1, 8, 0),
                       {"when": "每交易日 06:00"}) <= dc.DEFAULT_MAX_PAGES)

# 刊期解析：标题是唯一权威来源
check("刊期解析：从标题取 YYYY年M月D日",
      dc.draft_date("# 新闻早报　2026年12月6日　星期日　农历十月廿八")
      == datetime(2026, 12, 6))
check("刊期解析：取不到返回 None（交人工判断，不猜）",
      dc.draft_date("# 无日期标题\n正文") is None)

# ---------------------------------------------------------------- ⑨ 口径联动
# 证明是真算出来的：改稿件必须改结论
rep3 = dc.diff(pages, [], kind="早报", now=datetime(2026, 12, 4, 7, 30))
check("口径联动：空稿时同一页全进疑似漏采",
      len(rep3["miss"]) >= 1, str(rep3["miss"]))
check("口径联动：加稿后结论随之改变",
      len(rep3["miss"]) > len(rep["miss"]))

# 补上稿件后漏采减少
rep4 = dc.diff(pages, drafts + [
    "- **银龙股份拟定增募资不超6亿元**：用于预应力材料。（来源：[x](http://x)｜发布：12月4日）"],
    kind="早报", now=datetime(2026, 12, 4, 7, 30))
check("口径联动：补采后漏采减少",
      len(rep4["miss"]) < len(rep3["miss"]),
      "补前 %d 补后 %d" % (len(rep3["miss"]), len(rep4["miss"])))

# ---------------------------------------------------------------- ⑩ 稿件拆条
md_sample = (
    "# 新闻午报　2026年12月4日　星期五　农历十月廿六\n\n"
    "## 一、午报速览\n\n"
    "1. **头条标题** 正文。（[媒体](http://a)｜12月4日）\n\n"
    "## 二、国内要闻\n\n"
    "- **条目甲**：正文。（来源：[媒体](http://b)｜发布：12月4日）\n"
    "- **条目乙**：正文。（来源：[媒体](http://c)｜发布：12月4日）\n"
)
di = dc.draft_items(md_sample)
check("稿件拆条：速览与正文都收",
      len(di) == 3, str(len(di)))
check("稿件拆条：不含标题行与分隔线",
      not any(x.startswith("#") or x.startswith("---") for x in di))
check("稿件拆条：空稿返回空列表",
      dc.draft_items("") == [])

# 链接不影响比对（去链接语法后仍在）
check("稿件拆条：条目保留正文可读文本",
      any("条目甲" in x for x in di))

print("\n共 %d 项，通过 %d，失败 %d" % (PASS + FAIL, PASS, FAIL))
sys.exit(1 if FAIL else 0)
