# -*- coding: utf-8 -*-
"""措施 36 边界样本：一条链接被 N 个正文条目共用（机检 6g）

依据《编务学习与能力提升机制》1.2：能机检的写进 selfcheck.py，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测函数：selfcheck._share_entries(body) -> {url: (条目数, 首条样例)}
          selfcheck.SHARE_B_THRESHOLD = 8

背景（2026-12-03 晚报）：
    一条 eastmoney 链接被 **12 个正文条目**共用，实际标题是
    《12月3日晚间沪深上市公司重大事项公告最新快递》——几十条公告的汇总页。
    读者点"金钼股份收购"会落到整篇公告清单，等于没有出处。
    **6d／6e 双双放行，只因「最新快递」不在 AGG_PAT 词表里。**

    这是本月第三次栽在"词表靠穷举"（前两次：措施 23「经纬早班车」、措施 32 v1/v2）。
    故 6g 不再看标题，只看结构：N 个正文条目共用同一条链接。

    为什么不用标题判据：凡是「标题像不像 X」，就一定会被 X' 绕过。
    今天这个词叫"最新快递"，明天可以叫"盘后速览""公告一览""要闻追踪"——
    补词永远慢一步，而"12 条共用一条链"这个结构信号跑不掉。

八类样本：
  A 当天实况（必须报）——本条要防的就是它
  B 历史同型（11-28 早餐 24、11-24 新闻联播 10，必须报）
  C 正向防误杀：同一政策的多条分项共用官方发布，7 条须放行
  D 边界值：7 不报／8 报／9 报——阈值位置本身
  E 速览不得计入：速览是索引，同一条新闻在速览与正文各出现一次属正常
  F 一行挂多链的计数口径——不得少算，也不得把速览算进来
  G 脏输入不得崩
  H 阈值常量本身：改动必须显式，不许被顺手调低

运行：python 07_临时/test_share36.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import selfcheck as sc  # noqa: E402

U = "https://finance.eastmoney.com/a/202612033946680473.html"
U2 = "https://www.mfa.gov.cn/fyrbt/202612/t1.shtml"


def doc(n_items, per=1, skim=0, url=U, multi=False):
    """造一份最小成稿：速览节 + 九个正文节，正文放 n_items 个条目。"""
    lines = ["# 测试稿", "", "## 一、速览", ""]
    for i in range(skim):
        lines.append(f"- 速览第{i+1}条（来源：[东方财富网]({url})｜发布：12月3日）")
    lines += ["", "## 二、国内要闻", ""]
    for i in range(n_items):
        if multi:
            lines.append(f"- 第{i+1}条内容（来源：[东方财富网]({url})｜另见"
                         f"[外交部]({U2})｜发布：12月3日）")
        else:
            for _ in range(per):
                pass
            lines.append(f"- 第{i+1}条内容（来源：[东方财富网]({url})｜发布：12月3日）")
    return "\n".join(lines)


CASES = [
    # (编号, 说明, body, url, 期望条目数, 类别)
    ("01", "12-03 晚报实况：一条链接 12 个正文条目共用（公告清单汇总页）",
     doc(12), U, 12, "A 当天实况"),
    ("02", "11-28 早报实况：《陆家嘴财经早餐》被 24 个条目共用",
     doc(24), U, 24, "B 历史同型"),
    ("03", "11-24 晚报实况：《新闻联播》一条公众号被 10 个条目共用",
     doc(10), U, 10, "B 历史同型"),

    ("04", "正向：同一政策的多条分项共用一份官方发布，7 条——须放行",
     doc(7), U, 7, "C 正向防误杀"),
    ("05", "正向：3 条共用——正常（同一条新闻的多项数据）",
     doc(3), U, 3, "C 正向防误杀"),
    ("06", "正向：1 条独占——最常见形态",
     doc(1), U, 1, "C 正向防误杀"),

    ("07", "边界：7 条不报（低于阈值）",
     doc(7), U, 7, "D 边界值"),
    ("08", "边界：8 条须报（等于阈值）",
     doc(8), U, 8, "D 边界值"),
    ("09", "边界：9 条须报",
     doc(9), U, 9, "D 边界值"),

    ("10", "速览 8 条全挂同一链，正文只有 2 条——速览不计，须报 2 不报 10",
     doc(2, skim=8), U, 2, "E 速览不计"),
    ("11", "速览 20 条 + 正文 1 条：若把速览算进来就误报，须报 1",
     doc(1, skim=20), U, 1, "E 速览不计"),

    ("12", "一行挂多链：8 条各挂同一条主链＋一条副链，主链须计 8",
     doc(8, multi=True), U, 8, "F 多链计数"),
    ("13", "一行挂多链时副链同样计数（F 口径：链接是计数对象）",
     doc(8, multi=True), U2, 8, "F 多链计数"),

    ("14", "脏输入：空文档不得崩",
     "", U, 0, "G 脏输入"),
    ("15", "脏输入：只有标题没有正文节",
     "# 只有标题\n", U, 0, "G 脏输入"),
    ("16", "脏输入：正文节但没有条目行",
     "# 测试\n\n## 一、速览\n\n## 二、国内要闻\n\n正文段落不带 - 前缀。\n",
     U, 0, "G 脏输入"),

    ("17", "阈值常量须为 8——今天定了 8，明天不许被人静默改成 4",
     None, None, 8, "H 阈值常量"),
]


def main():
    bad = 0
    print(f"措施 36 机检 6g 边界样本　共 {len(CASES)} 组")
    print("=" * 68)
    for no, desc, body, url, want, cat in CASES:
        if body is None:                     # H 类：直接查常量
            got = sc.SHARE_B_THRESHOLD
            ok = got == want
            detail = f"SHARE_B_THRESHOLD={got}"
        else:
            cnt = sc._share_entries(body)
            got = cnt.get(url, (0, ""))[0] if url else 0
            ok = got == want
            detail = f"计得 {got} 条（阈值 {sc.SHARE_B_THRESHOLD}，"
            detail += "应报" if got >= sc.SHARE_B_THRESHOLD else "应放行"
            detail += "）"
        if not ok:
            bad += 1
        print(f"  {no} [{'✓' if ok else '✗'}] {cat}　{desc}")
        if not ok:
            print(f"       期望 {want}　实得 {got}")
        else:
            print(f"       {detail}")
    print("=" * 68)
    if bad:
        print(f"✗ {bad}/{len(CASES)} 组失败")
        return 1
    print(f"✅ {len(CASES)}/{len(CASES)} 组全通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())