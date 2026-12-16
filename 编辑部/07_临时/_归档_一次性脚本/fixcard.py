# -*- coding: utf-8 -*-
p = "07_临时/日复盘卡_2026-11.md"
s = open(p, encoding="utf-8").read()
s = s.replace("③ 会重生成留痕单，凡是补稿后重跑 stage", "③`--stage` 会重生成留痕单，凡是补稿后重跑 stage")
s = s.replace("写完立即  复查，不靠 hit 计数自证", "写完立即 `diag` 复查，不靠 hit 计数自证")
open(p, "w", encoding="utf-8").write(s)
print("fixed")
