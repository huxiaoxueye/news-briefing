# -*- coding: utf-8 -*-
import io

p = "07_临时/日复盘卡_2026-12.md"
s = io.open(p, encoding="utf-8").read()

old = "**累计（12月）** | **18/28**"
assert old in s
s = s.replace(old, "**累计（12月）** | **19/29**", 1)

# 追加补记说明
tail_key = "本次同样补行即重算两处累计。**"
i = s.find(tail_key)
assert i > 0
ins = (
    "2026-12-10 21:01 补记：12-10 晚报（0/1，21:00:13／21:00:19 两次 `ret -2 prepare failed`、"
    "`--status` 返回码 8）一行，按明细主行 18/28→**19/29**、全部行 18/34→**19/35**，留痕率 30/30→**31/31**；"
    "本次同样补行即重算两处累计。"
)
s = s[: i + len(tail_key)] + ins + s[i + len(tail_key):]

s = s.replace("全部行 17/33→**18/34**", "全部行 17/33→**18/34**")
io.open(p, "w", encoding="utf-8").write(s)
print("累计已改 19/29")