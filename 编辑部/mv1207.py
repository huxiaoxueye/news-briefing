# -*- coding: utf-8 -*-
import io, re

p = "05_归档/2026-12/新闻晚报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

start_mark = "\n\n- **德力股份、焦作万方股东锦江集团被证监会立案"
i = s.find(start_mark)
assert i > 0
# 该条结束于下一个 "\n\n-" 或 "\n\n---"
j = s.find("\n\n", i + 5)
item = s[i:j]
s = s[:i] + s[j:]

# 插入到 *ST正平 条之后
k = s.find("- ***ST正平实控人之一金生光被留置")
assert k > 0
k_end = s.find("\n\n", k)
s = s[:k_end] + item + s[k_end:]

io.open(p, "w", encoding="utf-8").write(s)
print("moved ok, len=", len(s))