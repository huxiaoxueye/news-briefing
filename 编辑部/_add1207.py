# -*- coding: utf-8 -*-
import io, sys
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

# 1) 宏观政策 追加涉企收费办法
anchor = "- **国铁集团发布动车组列车计价新规"
add = ("- **首部涉企收费规章落地，2027年1月1日起施行** 市场监管总局、财政部近日联合印发《涉企收费违法行为处理办法》，"
       "全文十七条，是我国首部系统规制涉企收费违法行为的部门规章。办法将收费主体分为行政机关、事业单位、社会团体、特定领域经营者四类，"
       "逐条列明禁止情形，明确禁止变相强制收费、转嫁收费、搭车收费；处理上先退费后处置，可责令改正、限期退还、警告并处十万元以下罚款。"
       "“十四五”期间全国市场监管部门已退还企业172亿元。（[法治日报](https://www.legaldaily.com.cn/index/content/2026-12/07/content_9503619.html)｜12月7日见报）\n\n")
assert anchor in s
s = s.replace(anchor, add + anchor, 1)

# 2) 国际新闻 追加特朗普
anchor2 = "- **日本央行拟12月会议加息至1.5%**"
add2 = ("- **特朗普敦促美联储大幅降息，称美国利率“过高”** 当地时间12月6日，美国总统特朗普在社交媒体发文批评美国利率过高，"
        "将责任归咎于美联储，并敦促迅速大幅降息。他称美国目前不存在真正通胀、甚至出现通货紧缩，美联储政策导致住房市场陷入“停滞”，"
        "强调需要的不是小幅降息而是大幅降息，并称“时间至关重要”。此番表态与市场对12月加息25个基点的押注方向相反。"
        "（[央广网](https://www.cnr.cn/newscenter/sq/20261207/t20261207_527895107.shtml)｜12月7日）\n\n")
assert anchor2 in s
s = s.replace(anchor2, add2 + anchor2, 1)

# 3) 速览第6条换为涉企收费规章
old6 = ("6. **空客子公司欧航航材签约在广州白云机场综保区新建航材仓库**，面向华南航线提供航材仓储与配送。"
        "（[东方财富](https://finance.eastmoney.com/a/202612073948653113.html)｜12月7日）")
new6 = ("6. **首部涉企收费规章落地，2027年1月1日起施行。** 市场监管总局、财政部列明四类主体禁止情形，"
        "“十四五”期间已退还企业172亿元。（[法治日报](https://www.legaldaily.com.cn/index/content/2026-12/07/content_9503619.html)｜12月7日见报）")
assert old6 in s
s = s.replace(old6, new6)

io.open(p, "w", encoding="utf-8").write(s)
print("items=", sum(1 for l in s.split("\n") if l.startswith("- **")))