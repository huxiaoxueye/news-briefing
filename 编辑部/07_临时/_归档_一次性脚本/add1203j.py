# -*- coding: utf-8 -*-
import re, io, sys
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-03.md"
s = io.open(p, encoding="utf-8").read()
before = len(s)

# 1) 商务部回应 -> 宏观政策节末尾（工信部条之后、软件业条之前）
anchor1 = "- **前10月软件业务收入132352亿元同比增长8.1%"
i1 = s.find(anchor1)
assert i1 > 0
mofcom = ("- **商务部就美国发布中国「商业风险提示」答记者问：坚决反对污蔑抹黑**："
          "美东时间11月30日美国国务院、国土安全部、贸易代表办公室联合发布该提示，"
          "重点指向今年以来中国出台的部分法律法规。发言人表示相关立法借鉴多国经验、"
          "不针对特定国家、有关措施均为防御性，并列举美方在出口管制、市场准入、"
          "企业制裁等领域持续加严的限制措施。"
          "（来源：[南方财经网](https://www.sfccn.com/2026/12-3/2NMDE1MTVfMjMyNTc2NQ.html)｜发布：12月3日）\n\n")
s = s[:i1] + mofcom + s[i1:]

# 2) 振华重工合同 -> 公司新闻节末尾（*ST英飞条之后）
anchor2 = "- ***ST英飞拟引入国科控股等重整投资人"
i2 = s.find(anchor2)
assert i2 > 0
j2 = s.find("\n\n", i2)
zpmc = ("\n\n- **振华重工签1亿至1.2亿美元海上施工支持船舶建造合同，另获一艘同型船选择权**："
        "合同对方为塞浦路斯船东 EDT SHIPMANAGEMENT LTD，建造合同双方签字即生效；"
        "选择权是否行使取决于船东未来六个月的投资决策与融资情况。"
        "（来源：[巨潮资讯网](https://static.cninfo.com.cn/finalpage/2026-12-03/1225702922.PDF)｜发布：12月3日）")
s = s[:j2] + zpmc + s[j2:]

uniq = len(set(re.findall(r"\]\((https?://[^\)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % uniq, s)
io.open(p, "w", encoding="utf-8").write(s)
print("len", before, "->", len(s), "| uniq", uniq)
print("cnt1", s.count("商务部就美国发布中国"), "cnt2", s.count("振华重工签1亿至1.2亿美元"))