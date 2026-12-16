# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻晚报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

# 1) 宏观政策节追加“电网公平开放监管办法”（部委规章，必采①类）
anchor = "## 四、行业动态\n"
i = s.find(anchor)
assert i > 0
item1 = (
    "- **《电网公平开放监管办法》公布，2027年1月1日施行、升格为部门规章**："
    "该办法经国家发展改革委11月23日委务会议审议通过，首次由规范性文件升格为部门规章，"
    "细化电网企业8种违规情形并设行政处罚。要求业主自建接网工程投产后2年内完成回购，"
    "分布式新能源并网验收在受理后10个工作日内完成，接网业务全流程网上办理。"
    "（来源：[人民日报海外版](https://paper.people.com.cn/rmrbhwb/pc/content/202612/07/content_30195024.html)｜12月7日）\n\n"
)
s = s[:i] + item1 + s[i:]

# 2) 国际新闻追加“蓝色起源首轮外部融资”
anchor2 = "## 十、特别关注\n"
j = s.find(anchor2)
assert j > 0
item2 = (
    "- **蓝色起源完成超100亿美元A轮融资，投后估值逾1400亿美元**："
    "贝索斯旗下商业航天公司12月7日宣布完成成立以来首轮外部股权融资，"
    "由Coatue与贝索斯领投，亚马逊、英伟达、OpenAI及富达、高盛资管等参与，认购超额。"
    "资金用于提升新格伦火箭发射频次、部署TeraWave与Project Sunrise卫星星座；"
    "后者规划5.16万颗卫星构建轨道数据中心。"
    "（来源：[每日经济新闻](https://www.nbd.com.cn/articles/2026-12-07/4671952.html)｜12月7日）\n\n"
)
s = s[:j] + item2 + s[j:]

io.open(p, "w", encoding="utf-8").write(s)
print("ok", len(s))