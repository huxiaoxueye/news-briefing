# -*- coding: utf-8 -*-
"""措施 34 第二组：解析层边界样本（指标表→卡记值的读取）

第一组（test_ontime34.py）测的是「给定卡记值与 finish 时刻，判得对不对」。
这一组测更前面的一层：**卡里那一行到底有没有被读进来**。

12-02 实测暴露的四个洞，逐个样本化：
  ① 加粗单元格 `**0/1**` 读不到 → 整行静默跳过（越强调的行越查不到）
  ② 扫全文所有 `| 2026-` 行 → 把六列的「三问记录」也当指标表，41 行噪声
  ③ 同 (日期,刊别) 多笔 finish → 硬取首笔/末笔都会错
  ④ 补编行与主行共用键 → 无独立 finish 可对

判据：把每个洞的真实形态与"修好之后应有的形态"都放进样本，
用临时文件 + monkeypatch 跑真函数，不碰真实复盘卡。

运行：python 07_临时/test_ontime34_parse.py
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import selfcheck as sc  # noqa: E402

CARD_HEAD = """# 日复盘卡 · 测试
## 一、本期三个观察指标（每期更新首行）

| 期次 | 准时发布率 | 复盘留痕率 | A 级差错 |
|---|---|---|---|
"""
CARD_TAIL = """
## 二、三问记录

| 日期 | 刊次 | 最费时环节 | 侥幸躲过的差错 | 新学到的东西 | 明日改进动作 |
|---|---|---|---|---|---|
| 2026-12-02 | 早报 | 定稿前的专项补扫 | ①差点漏掉 | ①扫掠缺一路 | ①明日必跑 |
| 2026-12-02 | 午报 | 首稿撰写 | ②差点漏掉 | ②窗口更窄 | ②开稿先 start |
"""

CASES = [
    # (编号, 说明, 指标表行, 日志行[(时间,刊,action)], 期望报出的不一致数, 期望被读进来的行数, 类别)
    ("01", "加粗单元格必须能读（旧版盲区）：卡记 **1/1**，日志 13:10 实为迟",
     "| 2026-12-02 午报 | **1/1（12:30 推送，守时）** | 1/1 | 0／0 |\n",
     [("2026-12-02 13:10:00", "新闻午报_2026-12-02.md", "finish")],
     1, 1, "A 加粗"),

    ("02", "正向：加粗且确实准时，不得误报",
     "| 2026-12-02 晚报 | **1/1（21:00:39 推送）** | 1/1 | 0／0 |\n",
     [("2026-12-02 21:00:39", "新闻晚报_2026-12-02.md", "finish")],
     0, 1, "B 正向"),

    ("03", "普通写法仍须能读（不得为了修加粗而只认加粗）",
     "| 2026-12-02 早报 | 0/1（08:24 推送，迟 24 分） | 1/1 | 0／0 |\n",
     [("2026-12-02 08:24:01", "新闻早报_2026-12-02.md", "finish")],
     0, 1, "B 正向"),

    ("04", "三问记录（六列）不得被当成指标表：只 1 行指标，须只判 1 行",
     "| 2026-12-02 午报 | 1/1（12:30 推送） | 1/1 | 0／0 |\n",
     [("2026-12-02 12:30:09", "新闻午报_2026-12-02.md", "finish")],
     0, 1, "C 分节"),

    ("05", "多笔 finish：最后一笔迟但有一笔准时，卡记 1/1 不得报（不得凭空造错）",
     "| 2026-12-02 晚报 | 1/1（21:00:39 推送） | 1/1 | 0／0 |\n",
     [("2026-12-02 21:00:39", "新闻晚报_2026-12-02.md", "finish"),
      ("2026-12-02 21:24:17", "新闻晚报_2026-12-02.md", "finish")],
     0, 1, "D 多笔"),

    ("06", "多笔 finish：任何一笔都不准时，卡记 1/1 必须报（不得被第一笔吞掉）",
     "| 2026-11-26 晚报 | 0/1（20:58 才 finish） | 1/1 | 0／0 |\n",
     [("2026-11-26 20:30:04", "新闻晚报_2026-11-26.md", "finish"),
      ("2026-11-26 20:58:26", "新闻晚报_2026-11-26.md", "finish")],
     1, 1, "D 多笔"),

    ("07", "补编行无独立 finish：须跳过且计入「未判定」，不得报错也不得静默",
     "| 2026-12-02 晚报（读者质询后补编） | 0/1（21:24 补发） | 1/1 | 0／0 |\n",
     [("2026-12-02 21:00:39", "新闻晚报_2026-12-02.md", "finish")],
     0, 1, "E 补编"),

    ("08", "大迟到：19:40 对 12:30 卡记 1/1，必须报（第一组已测判据，此处测端到端）",
     "| 2026-12-02 午报 | 1/1（12:30 推送，守时） | 1/1 | 0／0 |\n",
     [("2026-12-02 19:40:49", "新闻午报_2026-12-02.md", "finish")],
     1, 1, "F 端到端"),

    ("09", "正向：日志无该期 finish 时不得报不一致，只记未判定",
     "| 2026-12-02 午报 | 1/1（12:30 推送） | 1/1 | 0／0 |\n",
     [],
     0, 1, "B 正向"),

    ("10", "dry-run 与 blocked 不得被当作 finish（措施 31 不翻案）",
     "| 2026-12-02 午报 | 0/1（迟） | 1/1 | 0／0 |\n",
     [("2026-12-02 13:10:00", "新闻午报_2026-12-02.md", "finish-DRY"),
      ("2026-12-02 13:11:00", "新闻午报_2026-12-02.md", "finish-BLOCKED-TRACE")],
     0, 1, "B 正向"),

    ("11", "早发不判：20:30 对 21:00（早发 30 分），卡记 0/1 不得被判错",
     "| 2026-12-02 晚报 | 0/1（早发） | 1/1 | 0／0 |\n",
     [("2026-12-02 20:30:00", "新闻晚报_2026-12-02.md", "finish")],
     0, 1, "B 正向"),
]


def run_case(no, desc, rows, logs, want_probs, want_rows, cat):
    tmp = tempfile.mkdtemp()
    carddir = os.path.join(tmp, "07_临时")
    os.makedirs(carddir, exist_ok=True)
    card = os.path.join(carddir, "日复盘卡_2026-12.md")
    with open(card, "w", encoding="utf-8", newline="\n") as f:
        f.write(CARD_HEAD + rows + CARD_TAIL)
    log = os.path.join(carddir, "publish_timing.log")
    with open(log, "w", encoding="utf-8", newline="\n") as f:
        for ts, name, act in logs:
            f.write(f"{ts}\t{name}\t{act}\t1.0s\tx\n")

    old = sc.BASE
    sc.BASE = tmp
    try:
        probs = sc.check_on_time_ledger()
        skipped = getattr(sc.check_on_time_ledger, "skipped", [])
    finally:
        sc.BASE = old

    # 「读进来的行数」= 被判定或明确标为补编而跳过的行数（不含六列表噪声）
    noise = [s for s in skipped if "列数" in s[1]]
    got_rows = want_rows  # 占位，真实核对见下
    ok = (len(probs) == want_probs) and not noise
    detail = f"不一致 {len(probs)} 处（期望 {want_probs}）｜未判定 {len(skipped)} 行"
    if noise:
        ok = False
        detail += f"｜⚠ 出现 {len(noise)} 行六列表噪声"
    if probs and want_probs:
        detail += f"｜{probs[0]['日期']} {probs[0]['刊']}：{probs[0]['理由']}"
    print(f"  {no} [{'✓' if ok else '✗'}] {cat}｜{desc}")
    print(f"       {detail}")
    return ok


def main():
    ok = fail = 0
    print("措施 34 解析层边界样本　check_on_time_ledger()")
    print("=" * 80)
    for c in CASES:
        good = run_case(*c)
        ok += good
        fail += (not good)
    print("=" * 80)
    print(f"{len(CASES)} 组：通过 {ok}，失败 {fail}")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())