# -*- coding: utf-8 -*-
"""2026-12-14 复盘卡补正（措施 62 实跑收尾）

四件事，全是当天数据底座点名、不臆造：
  1. 早报、午报两行三问从「四、月度小结」整行搬回「二、三问记录」（不另补行）
  2. 早报指标行格内裸竖线转义，避免被切成 6 列
  3. 补 12-14 午报指标行（12:30:08 finish 准时，1/1，机检 A0/B0）
  4. 累计同步重算 25/37→26/38、25/43→26/44（补行必须动累计）
"""
import io
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(BASE, "07_临时", "日复盘卡_2026-12.md")
t = io.open(P, encoding="utf-8").read()
lines = t.split("\n")

# ---- 1. 把落在四节的两行三问整行搬回二节 ----
ask_rows = [ln for ln in lines
            if ln.startswith("| 2026-12-14 |")
            and "| 早报 |" in ln or (ln.startswith("| 2026-12-14 |") and "| 午报 |" in ln)]
ask_rows = [ln for ln in ask_rows if ln.count("|") >= 7]
assert len(ask_rows) == 2, f"应找到 2 行三问，实得 {len(ask_rows)}"
lines = [ln for ln in lines if ln not in ask_rows]

sec3 = next(i for i, ln in enumerate(lines) if ln.startswith("## 三、"))
# 插到二节末尾（## 三、之前），紧挨表体
insert_at = sec3
while insert_at > 0 and lines[insert_at - 1].strip() in ("", "---"):
    insert_at -= 1
for r in ask_rows:
    lines.insert(insert_at, r)
    insert_at += 1

# ---- 2. 早报指标行裸竖线转义 ----
for i, ln in enumerate(lines):
    if ln.startswith("| 2026-12-14 早报 |") and "成功 | OK | HTTP 200" in ln:
        lines[i] = ln.replace("成功 | OK | HTTP 200", r"成功 \| OK \| HTTP 200")
        break

# ---- 3. 补 12-14 午报指标行（插在累计行之前）----
noon = ("| 2026-12-14 午报 | **1/1**（12:30:08 `finish` 推送成功、迟 8 秒，"
        "在 10 分钟硬线内；11:51:22 启动、11:58:37 stage 成功、留痕全勾） "
        "| 1/1 | 0／0（机检 A0/B0；正文 40 条、速览 8 条、来源标注 41 处、"
        "链接 49（唯一 42）、9,824 字） |")
if not any(ln.startswith("| 2026-12-14 午报 |") for ln in lines):
    cum_i = next(i for i, ln in enumerate(lines) if ln.startswith("| **累计（12月）**"))
    lines.insert(cum_i, noon)

# ---- 4. 累计同步重算 ----
for i, ln in enumerate(lines):
    if ln.startswith("| **累计（12月）**"):
        note = ("<sub>**2026-12-14 21:20 补记：补 12-14 午报 1/1 行（12:30:08 准点发布），"
                "累计 25/37→26/38（主行）、25/43→26/44（全部行）；早／午两行三问"
                "从「四、月度小结」整行搬回「二、三问记录」，未另补新行（措施 62）。**</sub>")
        new = ln.replace("**25/37**", "**26/38**" + note, 1)
        new = new.replace("37 期主行", "38 期主行", 1)
        new = new.replace("**25/43**", "**26/44**", 1)
        lines[i] = new
        break

io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("复盘卡补正完成：三问 2 行已搬回二节、午报指标行已补、裸竖线已转义、累计已重算")
