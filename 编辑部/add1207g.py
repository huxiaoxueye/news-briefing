# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻晚报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

anchor = "## 九、国际新闻\n\n"
i = s.find(anchor)
assert i > 0

item = (
    "- **英伟达盘前跌幅扩大至5%，花旗将目标价由240美元下调至190美元**："
    "12月7日美股盘前英伟达跌5%、报131.7美元。花旗分析师马利克称公司治理问题比基本面更重要，"
    "将目标价由240美元降至190美元、对应2027年预期市盈率由15倍降至12倍，"
    "并因东南亚AI芯片管制趋严下调2028年营收与每股盈利预测，维持买入评级。"
    "公司未能在12月4日前提交10-Q季报。当日为美股23小时交易首日。"
    "（来源：[格隆汇·新浪财经](https://cj.sina.com.cn/articles/view/5115326071/130e5ae77020035es2)｜12月7日）\n\n"
)

s = s[: i + len(anchor)] + item + s[i + len(anchor):]
io.open(p, "w", encoding="utf-8").write(s)
print("ok", len(s))