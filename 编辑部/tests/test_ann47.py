#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""措施 47 专项自检（二）：公告类条目须附法定披露原文（selfcheck 6k）

锁四件事：
  ① A 股公司公告类条目缺巨潮/交易所原文 → 必须报 B
  ② 货币政策、海外、监管会议不得误报（实测误报 7 条的教训）
  ③ 已附原文的条目必须放行
  ④ 判据必须真实生效（负向验证）

【实测校准过程——判据是试出来的，不是想出来的】
初版只按公告动作词匹配，误报 7 条：
  「央行开展逆回购」（货币操作不是公司公告）
  「海外投资者减持美债」（海外主体）
  「韩国放宽回购申报限额」（海外监管）
  「国库现金管理中标」（财政部招投标）
第二版加公司名后缀白名单（股份/科技/集团…），结果**漏掉**紫金矿业、
中航光电——矿业、光电不在后缀表里。**白名单是错的**：
公司名后缀无穷无尽，靠枚举必然漏。
第三版改用「6 位股票代码」或「**公司名**：」简报写法识别 A 股主体，
命中 45 条、误报 0 条。

【判据来源】全部直接引用 selfcheck 的模块级正则，不在测试内重写一份。
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

import selfcheck as sc  # noqa: E402

CASES = []


def check(name, cond, detail=""):
    CASES.append((name, bool(cond), detail))


# ---------------------------------------------------------------- ① 正向：必须报
BODY_MISS = """
## 七、公司新闻

- **长鑫科技**：审议通过25亿元至50亿元回购方案，回购价格不超过63.78元/股。（来源：[财联社](https://www.cls.cn/detail/2539582)｜见报：11月20日早间）
- **紫金矿业**：拟以20亿元至30亿元回购A股股份，回购价不超过35元/股。（来源：[财联社](https://www.cls.cn/detail/2539582)｜见报：11月20日早间）
"""

BODY_OK = """
## 七、公司新闻

- **长鑫科技**：审议通过25亿元至50亿元回购方案。（来源：[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-04/1225707131.PDF)｜11月20日）
"""

BODY_MON = """
## 三、宏观政策

- **央行开展3795亿元隔夜逆回购**，单日净回笼6880亿元。（来源：[同花顺·金十数据](https://m.10jqka.com.cn/20261120/c682031492.shtml)｜11月20日）
- **海外美债持仓锐减**：9月海外投资者持有美债环比减755亿美元，日本、中国大陆、英国同步减持。（来源：[财联社](https://www.cls.cn/detail/2539381)｜11月20日）
- **韩国KOSPI跌超5%**，交易所启动SIDECAR机制；韩方放宽回购申报限额。（来源：[第一财经·网易](https://www.163.com/dy/article/X.html)｜11月23日）
- 财政部、中国人民银行进行国库现金管理商业银行定期存款招投标，**中标**总量1000亿元。（来源：[中国金融信息网](https://www.cnfin.com/x)｜11月20日）
"""


def _issues(body, tmpname="_6k_tmp.md"):
    """跑 selfcheck.check()，返回 issues 列表。

    check() 返回 dict（issues / warns / stats），签名是 check(path)。
    """
    p = os.path.join(BASE, "07_临时", tmpname)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    head = ("# 新闻午报　2026年12月4日　星期五　农历十月廿六\n\n")
    tail = ("\n---\n\n**声明**：本期严格执行午报时间窗口。"
            "全部链接成稿前已完成 GET 验活（1 条唯一链接均返回 200）。"
            "本简报仅供参考，不构成投资建议。\n")
    with open(p, "w", encoding="utf-8") as f:
        f.write(head + body + tail)
    try:
        res = sc.check(p)
    finally:
        if os.path.exists(p):
            os.remove(p)
    return res.get("issues", []) if isinstance(res, dict) else []


def _has6k(issues):
    return [i for i in issues
            if isinstance(i, tuple) and len(i) >= 3
            and "公告类条目缺法定披露原文" in str(i[2])]


# 判据本身必须存在且非空
check("COMP_ANN 动作词表非空", bool(sc.COMP_ANN.pattern))
check("EXCL_ANN 排除词表非空", bool(sc.EXCL_ANN.pattern))
check("A_CODE 匹配 6 位股票代码",
      sc.A_CODE.search("长鑫科技（688981）回购") is not None)
check("A_CODE 不匹配 5 位或 7 位数字",
      sc.A_CODE.search("金额12345元") is None
      and sc.A_CODE.search("编号1234567") is None)
check("A_BOLD 匹配简报写法「**公司名**：」",
      sc.A_BOLD.search("- **长鑫科技**：审议通过") is not None)
check("A_BOLD 不匹配无冒号的加粗",
      sc.A_BOLD.search("**长鑫科技回购方案**获通过") is None)
check("ANN_ORIGIN 认巨潮 PDF",
      sc.ANN_ORIGIN.search(
          "http://static.cninfo.com.cn/finalpage/x.PDF") is not None)
check("ANN_ORIGIN 认沪深交易所",
      sc.ANN_ORIGIN.search("https://www.szse.cn/x") is not None
      and sc.ANN_ORIGIN.search("https://www.sse.com.cn/x") is not None)
check("ANN_ORIGIN 不认财联社",
      sc.ANN_ORIGIN.search("https://www.cls.cn/detail/1") is None)

# 排除词必须真的能排掉四类误报源
for tag, txt in [
    ("央行逆回购", "央行开展3795亿元隔夜逆回购"),
    ("海外减持美债", "海外投资者持有美债环比减755亿美元，减持"),
    ("韩国回购申报", "韩国KOSPI跌超5%，交易所启动SIDECAR；放宽回购申报"),
    ("国库现金中标", "财政部进行国库现金管理招投标，中标总量1000亿元"),
]:
    check("EXCL_ANN 排除「%s」" % tag, sc.EXCL_ANN.search(txt) is not None)

# ---------------------------------------------------------------- ② 真实运行
try:
    _i_miss = _issues(BODY_MISS)
    _i_ok = _issues(BODY_OK)
    _i_mon = _issues(BODY_MON)
    _ran = True
except Exception as e:                      # noqa: BLE001
    _ran = False
    _err = "%s: %s" % (type(e).__name__, e)

check("selfcheck.check() 可正常调用", _ran, "" if _ran else _err)

if _ran:
    _m = _has6k(_i_miss)
    check("缺原文的公告条目必须报出", len(_m) >= 2, "实报 %d 条" % len(_m))
    check("报出内容点名具体公司",
          any("长鑫科技" in str(x[2]) or "紫金矿业" in str(x[2]) for x in _m))
    check("报出内容给出 cnfeed 补救指引",
          any("cnfeed" in str(x[2]) for x in _m))
    check("缺原文判 B 不判 A（不得逼编辑删条目）",
          all(x[0] == "B" for x in _m), str([x[0] for x in _m]))

    check("已附巨潮原文的条目必须放行", len(_has6k(_i_ok)) == 0,
          str(_has6k(_i_ok)))

    _mm = _has6k(_i_mon)
    check("货币政策／海外／监管会议零误报", len(_mm) == 0,
          "误报 %d 条：%s" % (len(_mm), [str(x[2])[:60] for x in _mm]))

# ---------------------------------------------------------------- ③ 负向
# 判据必须能判 False：先确认基线，再确认破坏后真的失败。
check("负向基线：EXCL_ANN 对普通公司公告不匹配",
      sc.EXCL_ANN.search("长鑫科技审议通过25亿元回购方案") is None)
check("负向基线：COMP_ANN 对无关行不匹配",
      sc.COMP_ANN.search("今日天气晴，气温 12 摄氏度") is None)
check("负向基线：ANN_ORIGIN 对媒体页不匹配",
      sc.ANN_ORIGIN.search("https://news.qq.com/rain/a/x") is None)

# 破坏排除词表后，货币政策行必须开始误报——证明排除词真的在起作用
_orig = sc.EXCL_ANN
try:
    sc.EXCL_ANN = re.compile(r"永不匹配ZZZ")
    _i_broken = _issues(BODY_MON) if _ran else []
    _broken_hits = len(_has6k(_i_broken))
finally:
    sc.EXCL_ANN = _orig

check("负向：去掉排除词后货币政策行开始误报（证明排除词真实生效）",
      _ran and _broken_hits > 0,
      "破坏后误报 %d 条" % _broken_hits)

# 还原后必须恢复零误报
if _ran:
    check("还原排除词后恢复零误报", len(_has6k(_issues(BODY_MON))) == 0)


def main():
    bad = 0
    print("措施 47 专项自检（二）：公告类条目须附法定披露原文（6k）")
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
        print("❌ 措施 47（6k）未通过")
        return 1
    print("✅ 措施 47（6k）全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
