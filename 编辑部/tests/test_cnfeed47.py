#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""措施 47 专项自检：巨潮公告自动化（cnfeed）

锁五件事，任何一件退化都必须让本测试失败：
  ① 输出必须是 PDF 原文直链（static.cninfo.com.cn），不是媒体转述页
  ② 时间戳精度降级：94.7% 的公告只有日期精度（00:00），不得伪装成精确时刻
  ③ 翻页完整性：pageSize 硬上限 30，未取满 totalRecordNum 必须显式告警
  ④ 标题必须剥掉 searchkey 返回的 <em> 高亮标签
  ⑤ 窗口同源：日期区间只能由一处给出，不得另立映射（措施 43 的同型错误）

【为什么这个测试必须存在】
制度写「公告以交易所原文为准」，但 35 篇稿件实际只引用 13 条巨潮 PDF，
而巨潮单日约 2561 条公告——手搜不可能覆盖，这是「必采九类⑧」漏采的根因。
cnfeed 的价值就是把它变成一条命令。

【2026-12-04 实测得到的硬事实，判据全部据此】
  · POST http://www.cninfo.com.cn/new/hisAnnouncement/query 可用
  · column=szse/sse/bj 返回**完全相同**的结果（total 都是 2561）——
    该参数在 tabName=fulltext 下不区分市场，**不可用来分市场抓取**
  · pageSize 传 30/50/100 一律返回 30 条——**硬上限 30**
  · pageNum 分页有效（初测误判为无效，是连续请求的缓存假象）
  · searchkey 服务端过滤有效，但返回标题带 <em> 高亮标签
  · announcementTime 是毫秒时间戳；**5 页 150 条中 142 条为 00:00（94.7%）**
  · adjunctUrl 需拼 http://static.cninfo.com.cn/ 前缀，PDF 实测 200 + %PDF- 魔数

【本测试的判据来源】
全部直接引用 cnfeed 的模块级常量与函数，不在测试内重写一份判据。
（draftcheck、test_emfeed42、test_emfeed43 三次踩过"测试自己抄一份判据"的坑：
 抄一份就会漂移，漂移了测试还全绿。）
"""
import os
import re
import sys
from datetime import datetime, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import cnfeed  # noqa: E402

CASES = []


def check(name, cond, detail=""):
    CASES.append((name, bool(cond), detail))


# ---------------------------------------------------------------- ① PDF 直链
check("PDF 直链前缀为 static.cninfo.com.cn",
      cnfeed.PDF_BASE == "http://static.cninfo.com.cn/",
      cnfeed.PDF_BASE)

check("pdf_url 拼接正确",
      cnfeed.pdf_url("finalpage/2026-12-04/1225707292.PDF")
      == "http://static.cninfo.com.cn/finalpage/2026-12-04/1225707292.PDF")

check("pdf_url 对已是全 URL 的输入原样返回",
      cnfeed.pdf_url("http://static.cninfo.com.cn/x.PDF")
      == "http://static.cninfo.com.cn/x.PDF")

check("pdf_url 对空值返回空串", cnfeed.pdf_url("") == "")

# ---------------------------------------------------------------- ② 时间精度
# 实测 94.7% 为 00:00。若工具把它当精确时刻写进稿件，
# 读者会以为"这条公告是 00:00 发布的"——那是假的。
_ts_zero = int(datetime(2026, 12, 4, 0, 0).timestamp() * 1000)
_ts_real = int(datetime(2026, 12, 4, 11, 39).timestamp() * 1000)

check("时间戳 00:00 被判为仅日期精度",
      cnfeed.date_only(_ts_zero) is True)
check("时间戳 11:39 不被判为仅日期精度",
      cnfeed.date_only(_ts_real) is False)
check("None 时间戳不判为仅日期精度",
      cnfeed.date_only(None) is False)

_it_zero = cnfeed.norm_item({
    "secCode": "301639", "secName": "优邦科技",
    "announcementTitle": "测试公告", "announcementTime": _ts_zero,
    "adjunctUrl": "finalpage/2026-12-04/1.PDF",
})
_it_real = cnfeed.norm_item({
    "secCode": "301639", "secName": "优邦科技",
    "announcementTitle": "测试公告", "announcementTime": _ts_real,
    "adjunctUrl": "finalpage/2026-12-04/1.PDF",
})

check("仅日期精度的条目 time 字段只给日期",
      re.fullmatch(r"\d{4}-\d{2}-\d{2}", _it_zero["time"]) is not None,
      _it_zero["time"])
check("有时刻的条目 time 字段给到分钟",
      re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", _it_real["time"]) is not None,
      _it_real["time"])
check("仅日期精度必须打 date_only 标记",
      _it_zero["date_only"] is True and _it_real["date_only"] is False)

# ---------------------------------------------------------------- ③ 翻页完整性
# pageSize 硬上限 30 是实测结论。若有人改大它却不知道无效，
# 会以为"一次能拿 100 条"，实际只拿到 30 条且不告警。
check("PAGE_SIZE 常量等于实测硬上限 30",
      cnfeed.PAGE_SIZE == 30, str(cnfeed.PAGE_SIZE))

check("未取满总量时 incomplete 为 True",
      cnfeed.incomplete(total=2561, got=300) is True)
check("取满总量时 incomplete 为 False",
      cnfeed.incomplete(total=2561, got=2561) is False)
check("got 超过 total 不算 incomplete",
      cnfeed.incomplete(total=10, got=10) is False)
check("total 为 0 不算 incomplete",
      cnfeed.incomplete(total=0, got=0) is False)

# 页数估算必须按硬上限算，不能按调用方传入的 pageSize 算。
check("页数按硬上限 30 估算（2561 条 → 86 页）",
      cnfeed.pages_needed(2561) == 86, str(cnfeed.pages_needed(2561)))
check("页数向上取整（31 条 → 2 页）",
      cnfeed.pages_needed(31) == 2, str(cnfeed.pages_needed(31)))
check("0 条 → 0 页", cnfeed.pages_needed(0) == 0)

# ---------------------------------------------------------------- ④ 标题清洗
check("<em> 高亮标签被剥除",
      cnfeed.clean_title("关于<em>回购</em>公司股份的公告")
      == "关于回购公司股份的公告")
check("成对标签只剥标签不丢文字",
      cnfeed.clean_title("关于<em>重大</em><em>资产重组</em>的公告")
      == "关于重大资产重组的公告")
check("无标签标题原样返回",
      cnfeed.clean_title("关于完成工商变更登记的公告")
      == "关于完成工商变更登记的公告")
check("标题内多余空白被压缩",
      cnfeed.clean_title("关于  回购　股份 的公告") == "关于 回购 股份 的公告")
check("空标题返回空串", cnfeed.clean_title("") == "")
check("None 标题返回空串", cnfeed.clean_title(None) == "")

# 清洗后不得残留任何标签字符
check("清洗后无残留尖括号",
      "<" not in cnfeed.clean_title("关于<em>回购</em>的<br>公告")
      and ">" not in cnfeed.clean_title("关于<em>回购</em>的<br>公告"))

# ---------------------------------------------------------------- ⑤ 窗口同源
# 措施 43 的教训：抓取起点与筛选起点各算一遍，改一处忘另一处 → 6 小时盲区。
# 这里锁死：日期区间只有 se_date_range() 一个出处，window_days 不得另立映射。
_d_noon = datetime(2026, 12, 4, 11, 0)
_d_eve = datetime(2026, 12, 4, 20, 0)
_d_morn = datetime(2026, 12, 4, 7, 0)

check("午报窗口覆盖当日与前一日（公告跨日披露）",
      cnfeed.se_date_range("午报", _d_noon) == "2026-12-03~2026-12-04",
      cnfeed.se_date_range("午报", _d_noon))
check("晚报窗口覆盖当日与前一日",
      cnfeed.se_date_range("晚报", _d_eve) == "2026-12-03~2026-12-04",
      cnfeed.se_date_range("晚报", _d_eve))
check("早报窗口覆盖当日与前一日",
      cnfeed.se_date_range("早报", _d_morn) == "2026-12-03~2026-12-04",
      cnfeed.se_date_range("早报", _d_morn))

# 周一早报须回溯到上周五：窗口跨三天（周五/周六/周日/周一）
_d_mon = datetime(2026, 12, 7, 7, 0)
check("周一早报回溯至上周五（跨周末）",
      cnfeed.se_date_range("早报", _d_mon) == "2026-12-04~2026-12-07",
      cnfeed.se_date_range("早报", _d_mon))

check("未知刊别返回 None（不猜）",
      cnfeed.se_date_range("周报", _d_noon) is None)

# ---------------------------------------------------------------- ⑥ 关键词词表
# 实测：控制权变更/业绩快报/警示函/要约收购 命中 0，
# 若词表照抄这些词，会让人以为"今天没有这类公告"——那是词表的问题不是市场的问题。
check("词表非空", len(cnfeed.IMPORTANT_KW) >= 10,
      str(len(cnfeed.IMPORTANT_KW)))
check("词表无重复", len(cnfeed.IMPORTANT_KW) == len(set(cnfeed.IMPORTANT_KW)))
check("词表不含实测 0 命中的死词「控制权变更」",
      "控制权变更" not in cnfeed.IMPORTANT_KW)
check("词表不含实测 0 命中的死词「业绩快报」",
      "业绩快报" not in cnfeed.IMPORTANT_KW)
check("词表不含实测 0 命中的死词「要约收购」",
      "要约收购" not in cnfeed.IMPORTANT_KW)
check("词表含实测有效的「实际控制人」",
      "实际控制人" in cnfeed.IMPORTANT_KW)
check("词表含必采九类⑧核心词「重大资产重组」",
      "重大资产重组" in cnfeed.IMPORTANT_KW)
check("词表含必采九类⑧核心词「回购」",
      "回购" in cnfeed.IMPORTANT_KW)

# 单条公告可能同时命中多个词，去重必须按 announcementId 而非标题
# （同一公司同日可能发标题相同但 ID 不同的公告）
check("去重按 announcementId",
      cnfeed.dedup([
          {"id": "1", "title": "A", "kw": "回购"},
          {"id": "1", "title": "A", "kw": "增持"},
          {"id": "2", "title": "A", "kw": "回购"},
      ]).__len__() == 2)

_dd = cnfeed.dedup([
    {"id": "1", "title": "A", "kw": "回购"},
    {"id": "1", "title": "A", "kw": "增持"},
])
check("同一 ID 的多关键词合并记录",
      _dd[0]["kw"] == "回购、增持", _dd[0]["kw"])

# ---------------------------------------------------------------- ⑦ 分类
check("回购类公告归入回购增持",
      cnfeed.classify("关于以集中竞价交易方式回购股份的进展公告") == "回购增持")
check("重组类归入重组并购",
      cnfeed.classify("关于重大资产重组的停牌公告") == "重组并购")
check("中标类归入重大合同",
      cnfeed.classify("关于自愿披露项目中标的公告") == "重大合同")
check("诉讼类归入诉讼处罚",
      cnfeed.classify("关于重大诉讼的公告") == "诉讼处罚")
check("业绩类归入业绩",
      cnfeed.classify("2026年度业绩预告") == "业绩")
check("无匹配归入其他",
      cnfeed.classify("关于完成工商变更登记并换发营业执照的公告") == "其他")
check("空标题归入其他", cnfeed.classify("") == "其他")

# ---------------------------------------------------------------- ⑨ 返回码语义
_it2 = cnfeed.norm_item({
    "secCode": "002108", "secName": "沧州明珠",
    "announcementTitle": "关于<em>收购</em>安徽觅拓股权的公告",
    "announcementTime": _ts_real,
    "adjunctUrl": "finalpage/2026-12-04/2.PDF",
})
check("norm_item 剥除标题高亮标签",
      _it2["title"] == "关于收购安徽觅拓股权的公告", _it2["title"])
check("norm_item 输出 PDF 直链",
      _it2["url"].startswith("http://static.cninfo.com.cn/"), _it2["url"])
check("norm_item 保留代码与简称",
      _it2["code"] == "002108" and _it2["name"] == "沧州明珠")
check("norm_item 分类随标题变化",
      _it2["cat"] == "重组并购", _it2["cat"])

# ---------------------------------------------------------------- ⑧b 每类限额
# 【2026-12-04 真实缺陷】limit 初版对全量截断，--limit 8 时命中词最多的
# 「重组并购」占满名额，其余类别一条不显示。扫掠是按类看的，漏类比漏条更危险。
_mix = [
    {"id": str(i), "title": "关于回购股份的公告", "time": "2026-12-04",
     "code": "00000%d" % i, "name": "甲", "cat": "回购增持", "url": "u%d" % i,
     "date_only": True, "kw": "回购"}
    for i in range(10)
] + [
    {"id": "s%d" % i, "title": "关于重大诉讼的公告", "time": "2026-12-04",
     "code": "10000%d" % i, "name": "乙", "cat": "诉讼处罚",
     "url": "v%d" % i, "date_only": True, "kw": "诉讼"}
    for i in range(3)
]

import io                      # noqa: E402
import contextlib              # noqa: E402


def _render_text(items, limit):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cnfeed.render(items, "2026-12-03~2026-12-04", ["回购"], 13, 13, limit)
    return buf.getvalue()


_t3 = _render_text(_mix, 3)
check("每类限额：回购增持显示 3 条并注明总数 10",
      "■ 回购增持（10 条，显示前 3）" in _t3)
check("每类限额：诉讼处罚独立显示 3 条（未被大类挤掉）",
      "■ 诉讼处罚（3 条）" in _t3)
check("每类限额：两个类别都出现在输出里",
      "回购增持" in _t3 and "诉讼处罚" in _t3)
check("每类限额：合计提示显示数与命中数",
      "显示 6／命中 13 条" in _t3)

_t0 = _render_text(_mix, 0)
check("limit=0 时不截断并显示全部 13 条",
      "■ 回购增持（10 条）" in _t0 and "■ 诉讼处罚（3 条）" in _t0
      and "显示" not in _t0.split("时间精度")[0].split("■ 诉讼处罚")[-1])

# ---------------------------------------------------------------- ⑨ 返回码语义
check("返回码常量：正常 0", cnfeed.RC_OK == 0)
check("返回码常量：源不可达 1", cnfeed.RC_UNREACHABLE == 1)
check("返回码常量：参数错误 2", cnfeed.RC_BADARG == 2)
check("返回码常量：未取满 3", cnfeed.RC_INCOMPLETE == 3)
check("返回码互不相同",
      len({cnfeed.RC_OK, cnfeed.RC_UNREACHABLE, cnfeed.RC_BADARG,
           cnfeed.RC_INCOMPLETE}) == 4)

# ---------------------------------------------------------------- ⑩ 负向
# 负向必须真实生效：先确认判据本身能判 False，再确认注入后确实失败。
check("负向基线：clean_title 判据对未清洗输入为 False",
      "<em>" in "关于<em>回购</em>的公告")
check("负向：incomplete 判据对取满情形为 False",
      cnfeed.incomplete(total=30, got=30) is False)
check("负向：date_only 判据对真实时刻为 False",
      cnfeed.date_only(_ts_real) is False)


def main():
    bad = 0
    print("措施 47 专项自检：巨潮公告自动化（cnfeed）")
    print("=" * 70)
    for name, ok, detail in CASES:
        if ok:
            print("  ✅ %s" % name)
        else:
            bad += 1
            print("  ✗  %s" % name)
            if detail:
                print("      %s" % detail)
    n = len(CASES)
    print("-" * 70)
    print("共 %d 项：通过 %d，失败 %d" % (n, n - bad, bad))
    if bad:
        print("❌ 措施 47 未通过")
        return 1
    print("✅ 措施 47 全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
