# -*- coding: utf-8 -*-
import io

p = "07_临时/日复盘卡_2026-12.md"
s = io.open(p, encoding="utf-8").read()

old = (
    "两次重试即停手，未做无谓空跑）** | 1/1 | "
)
new = (
    "两次重试即停手，未做无谓空跑。用户 22:17 发来「微信推送」激活会话后 `--finish` 一次重推成功（HTTP 200，3.3s），"
    "`--status` 返回码 0，台账「finish 22:17:36（共 1 次），此前失败 3 次，迟 77 分 36 秒」。判为不守时——"
    "与 12-06 晚报、12-08 晚报同一定论：重推成功不等于准时，通道失败也算迟到）** | 1/1 | "
)
assert old in s, "指标行锚点未匹配"
s = s.replace(old, new, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("复盘卡已补记重推成功")