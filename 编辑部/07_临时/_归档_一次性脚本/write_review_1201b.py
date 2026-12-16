# -*- coding: utf-8 -*-
"""给日复盘卡 2026-12 追加两行（2026-12-01）。

补两处缺口：
  ① 指标表缺「2026-12-01 午报」一行——当日晚报行已记、午报没记，
     累计 0/3 实际只覆盖早报两行＋晚报一行，午报这一期在指标表里不存在。
  ② 三问表缺午报一行——三刊中唯一准时的一期反而没有三问记录。

约束（上一轮教训）：追加行禁用整行 old_string 替换，按行索引插入＋回读校验列数。
只写能从留痕单／日志核实的事实，不臆造。
"""
P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/07_临时/日复盘卡_2026-12.md"

METRIC_MID = (
    "| 2026-12-01 午报 | 1/1（12:30:09 推送，晚 9 秒，在 10 分钟硬线内） "
    "| 1/1 | 0／0（机检 A0；必采清单 15／15 见报，无漏采） |"
)

QA_MID = (
    "| 2026-12-01 | 午报 | 12:03:48 首 stage → 12:05:37 重 stage → 12:30:09 finish，"
    "中间 24 分 32 秒全在等准点；没有分段计时，写作／压缩／核查三段真实耗时不可知 "
    "| ①初版把午后开盘前公告与盘后档混排在同一节，`selfcheck` 报「窗口终点」不符，"
    "改按 12:30 签发时刻重排；②二十余条篇幅落在 182—197 字，压在 200 字上限内但仍偏长，"
    "属「接近上限」未超，未强压；③最险的不是差错而是没记分段——三刊里唯一准时的一期，"
    "恰恰是唯一有计时起点的一期，却只有起点没有后续 "
    "| ①准时靠的不是快，是掐住了 stage 与 finish 的间隔：12:05 稿已成型，"
    "余下 25 分钟是纯等待，说明午报瓶颈不在写作而在「什么时候开始」；"
    "②`stageclock` 只有「采集 11:50:35」一个点，等于只知道几点开始找料，"
    "不知道写了多久、压了几轮——它是当日 1/15 里那唯一的 1，单独存在时几乎不提供信息 "
    "| ①次日午报 11:50 跑 `stageclock.py start 午报` 后，11:55／12:05／12:15／12:25 各 `mark` 一次，"
    "不再只记起点；②凡「已 stage 完、等准点」的时段，直接用日志 stage→finish 间隔核算，"
    "不必等分段齐全 |"
)

lines = open(P, encoding="utf-8").read().split("\n")


def find_last(prefix):
    idx = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    if not idx:
        raise SystemExit(f"未找到「{prefix}」行，停止（不做猜测性插入）")
    return idx[-1]


i_cum = find_last("| **累计（12月）**")
lines.insert(i_cum, METRIC_MID)
print(f"指标表插入于第 {i_cum + 1} 行前")

i_qa = find_last("| 2026-12-01 | 晚报（收口与迟到）")
lines.insert(i_qa + 1, QA_MID)
print(f"三问表插入于第 {i_qa + 2} 行后")

open(P, "w", encoding="utf-8").write("\n".join(lines))

s2 = open(P, encoding="utf-8").read()
rows = [l for l in s2.split("\n") if l.startswith("| 2026-12-01")]
bad = []
for r in rows:
    n = len(r.strip().strip("|").split("|"))
    if n not in (4, 6):
        bad.append((n, r[:40]))
print(f"\n12-01 相关行共 {len(rows)} 行")
print(f"列数异常：{len(bad)} 处" + (f" -> {bad}" if bad else " ✅ 无"))
m4 = [r for r in rows if len(r.strip().strip("|").split("|")) == 4]
m6 = [r for r in rows if len(r.strip().strip("|").split("|")) == 6]
print(f"指标表行（4 列）：{len(m4)}　三问表行（6 列）：{len(m6)}")
print("午报指标行在表内：", any("午报" in r for r in m4))
print("午报三问行在表内：", any("| 午报 |" in r for r in m6))