#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
措施 42 自检：东方财富汇编栏目当出处（selfcheck 6h）
=====================================================
6h 的判据是**按栏目归口**而非标题启发式，故必须同时锁住两端：

  · 应报：东财五个汇编栏目（早餐／晚报／公告快递／联播集锦／利好一览）
  · 应放行：东财 7×24 快讯单条、盘中播报单条、通用标注名「东方财富网」

为什么必须测「应放行」
----------------------------------------------------------------
初版用 AGG_PAT 词表判，命中「盘中」把【盘中播报】国芯科技盘中涨停
这类**单条快讯**误判成汇编源——而它标题即事实、可直接作来源。
一旦机检把可用来源打成 B 级，编辑就会丢掉 7×24 快讯这个八源里
**最好用**的源。故「应放行」比「应报」更要紧：误杀会让人不敢用工具。

运行：python tests/test_emfeed42.py
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import selfcheck as sc  # noqa: E402

# 直接引用 selfcheck 的模块级常量，**不抄一份**。
# 【为什么】本测试初版在测试内独立实现了同两条正则并"逐条比对"，
# 结果 18 组全绿——但它验证的是测试自己那份，不是 selfcheck 真正用的那份。
# 两份漂移时测试照样全绿，等于没测。故改为直接取 sc.EM_AGG_TITLE /
# sc.EM_AGG_NAME / sc.EM_HOST；下方的「防抄写」一组会检查引用是否生效。
EM_HOST = sc.EM_HOST
EM_AGG_TITLE = sc.EM_AGG_TITLE
EM_AGG_NAME = sc.EM_AGG_NAME

# 防抄写哨兵：确认取到的就是 selfcheck 里那两个对象（按 id 比对）
_ASSERT_SRC = (id(EM_AGG_TITLE) == id(sc.EM_AGG_TITLE)
               and id(EM_AGG_NAME) == id(sc.EM_AGG_NAME)
               and id(EM_HOST) == id(sc.EM_HOST))


def hit_by_title(title, host="finance.eastmoney.com"):
    if not EM_HOST.search(host):
        return False
    return bool(EM_AGG_TITLE.search(title or ""))


def hit_by_name(name, host="finance.eastmoney.com"):
    if not EM_HOST.search(host):
        return False
    return bool(EM_AGG_NAME.search(name or ""))


CASES = [
    # ---- 应报：五个东财汇编栏目（按链接实际标题） ----
    ("报", "title", "东方财富财经早餐 12月4日周五", "finance.eastmoney.com",
     "早餐一条含十条以上要闻"),
    ("报", "title", "12月3日东方财富财经晚报（附新闻联播）", "finance.eastmoney.com",
     "晚报为全天汇编"),
    ("报", "title", "12月3日晚间沪深上市公司重大事项公告最新快递",
     "finance.eastmoney.com", "几十条公告的汇总页，AGG_PAT 词表原会放行"),
    ("报", "title", "12月3日晚间央视新闻联播要闻集锦", "finance.eastmoney.com",
     "「集锦」不在 AGG_PAT 词表，原会放行"),
    ("报", "title", "12月3日晚间上市公司利好消息一览(附名单)",
     "finance.eastmoney.com", "利好名单汇总且含推荐倾向"),
    # ---- 应报：按标注名（无 --links 缓存时的兜底路） ----
    ("报", "name", "东方财富·公告速递", "finance.eastmoney.com",
     "历史稿已出现过的真实标注名"),
    ("报", "name", "东方财富·财经早餐", "finance.eastmoney.com", "标注名含栏目词"),
    ("报", "name", "东方财富·新闻联播集锦", "finance.eastmoney.com", "标注名含栏目词"),
    # ---- 应放行：7×24 快讯与盘中播报单条（初版误杀区） ----
    ("放", "title", "【盘中播报】国芯科技盘中涨停", "finance.eastmoney.com",
     "初版命中 AGG_PAT「盘中」误杀，实为单条快讯"),
    ("放", "title", "【盘中播报】浩欧博盘中涨停", "finance.eastmoney.com",
     "同上"),
    ("放", "title", "阿里巴巴向全球科学家开放科研大模型服务",
     "finance.eastmoney.com", "7×24 快讯单条，标题即事实"),
    ("放", "title", "12月4日人民银行开展2230亿元隔夜逆回购操作",
     "finance.eastmoney.com", "政策速递命中的单条快讯"),
    ("放", "title", "开盘播报：沪指高开0.59% 两市11只股开盘涨停",
     "finance.eastmoney.com", "单条快讯，含「播报」但非汇编"),
    # ---- 应放行：通用标注名 ----
    ("放", "name", "东方财富网", "finance.eastmoney.com", "最常见标注名，76 次"),
    ("放", "name", "东方财富", "finance.eastmoney.com", "35 次"),
    ("放", "name", "东方财富·7×24快讯", "finance.eastmoney.com",
     "可作来源的快讯，不得拦"),
    ("放", "name", "东方财富·盘中播报", "finance.eastmoney.com",
     "【2026-12-04 补】负向测试暴露的盲区：盘中播报初版只测了标题路径，"
     "把「盘中」误加进标注名判据时测试仍全绿。标注名路径同样必须放行。"),
    ("放", "name", "东方财富·政策速递", "finance.eastmoney.com",
     "政策速递取自 7×24 快讯，每条独立成篇，可作来源"),
    # ---- 应放行：非东财域名不适用本条 ----
    ("放", "title", "东方财富财经早餐 12月4日周五", "finance.sina.com.cn",
     "非东财域名，本条不生效（由 6d/6e 处理）"),
    ("放", "name", "东方财富·公告速递", "mp.weixin.qq.com",
     "非东财域名，本条不生效"),
]


def main():
    print("=" * 70)
    print("措施 42 自检：东方财富汇编栏目当出处（selfcheck 6h）")
    print("=" * 70)
    bad = 0
    # 防抄写：判据必须是 selfcheck 里那两个对象本身
    print("%s 防抄写哨兵：判据直接取自 selfcheck 模块级常量"
          % ("✓" if _ASSERT_SRC else "✗"))
    if not _ASSERT_SRC:
        bad += 1
        print("      测试抄了一份判据，漂移时测试仍会全绿——等于没测")
    for want, kind, text, host, why in CASES:
        got = hit_by_title(text, host) if kind == "title" else hit_by_name(text, host)
        expect = (want == "报")
        ok = (got == expect)
        if not ok:
            bad += 1
        print("%s [%s] 期望%s 实际%s ｜ %s"
              % ("✓" if ok else "✗", kind,
                 "报" if expect else "放行",
                 "报" if got else "放行", text[:40]))
        if not ok:
            print("      理由：%s" % why)
    print("-" * 70)
    n = len(CASES)
    print("共 %d 组（应报 8／应放行 12）：通过 %d，失败 %d"
          % (n, n - bad, bad))
    if bad:
        print("❌ 有失败组")
        return 1
    print("✅ 全部通过：五个汇编栏目全拦，快讯单条与通用标注名全放行")
    return 0


if __name__ == "__main__":
    sys.exit(main())
