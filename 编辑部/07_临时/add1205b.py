# -*- coding: utf-8 -*-
"""12-05 早报第二轮补录 4 条（政策2 + 公司2）"""
import io, sys, re
sys.path.insert(0, r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部")
from textmetric import plain_len

P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-05.md"
lines = io.open(P, encoding="utf-8").read().split("\n")

NEW3 = [
    '- **市场监管总局、财政部出台《涉企收费违法行为处理办法》，2027年1月1日起施行**：办法为国家市场监管总局、财政部令第131号，全文十七条，是首部系统规制涉企收费违法行为的部门规章。针对行政机关、事业单位、社会团体、行政审批中介机构以及金融、水电气热、电信、铁路、公路、港口、机场等领域经营者，划出四类典型违法行为红线，明确禁止变相强制收费、转嫁收费、搭车收费。处理措施为提醒敦促、行政约谈、责令改正、限期退还、警告及十万元以下罚款。（来源：[中国政府网](https://www.gov.cn/lianbo/202612/content_7087987.htm)｜12月4日）',
    '- **工信部公布2026年国家先进制造业集群名单，16个集群上榜、累计达96个**：名单含上海人工智能集群、深广韶人工智能集群、杭甬人工智能集群3个AI集群，杭甬绍台、宁苏常锡、深莞佛3个机器人集群，芜合安宣与成渝2个智能网联新能源汽车集群，广深珠等3个低空装备集群，合芜蚌滁等3个新型显示集群，以及桂西南关键金属材料、湘中南稀有金属新材料2个集群。工信部将建立综合竞争力评价与动态调整机制。（来源：[中国政府网](https://www.gov.cn/lianbo/202612/content_7087994.htm)｜12月4日）',
]
NEW7 = [
    '- **长鑫科技前十大流通股东合计持仓增约50%至4.2亿股，外资席位由1席增至4席**：12月4日晚披露回购事项股东名单，截至12月2日，沪港通渠道香港中央结算持股1.01亿股居首，第十大流通股东门槛由1920万股抬至2280万股。摩根士丹利、瑞银分别持3915万股、3546万股重回榜单，阿布达比投资局首次进入、持3238万股。第三季度单季营收1187.14亿元、同比增613.18%，毛利率89.53%。（来源：[新华财经](https://m.cnfin.com/gs-lb/zixun/20261204/4504858_1.html)｜12月4日）',
]
NEW5 = [
    '- **中国电信智能服务收入突破80亿元、同比增超70%，10月单月Token调用超120万亿**：12月4日2026数智科技生态大会上，董事长柯瑞文披露，10月Token调用规模较年初增长15倍，重点"AI+"产品累计用户近6000万。自研星辰超级智能体TeleAgent发布5个月用户超300万、日均Token消耗超3万亿；基于万卡昇腾910C集群与昇思框架训练的Xing-4.1已进入国产通用大模型前列。全国已有6个万卡级国产智算集群，将打造吉瓦级园区。（来源：[新华网](https://www.news.cn/info/20261204/5c7b053f63234112a8f1a7f5ee16fad1/c.html)｜12月4日）',
]

def insert_after_section(lines, sec_name, new_items):
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("## ") and sec_name in ln:
            start = i
            break
    if start is None:
        raise SystemExit("找不到节 " + sec_name)
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("## ") or lines[j].startswith("---"):
            end = j
            break
    last = None
    for j in range(end - 1, start, -1):
        if lines[j].startswith("- **"):
            last = j
            break
    return lines[:last + 1] + new_items + lines[last + 1:]

for t in NEW3 + NEW5 + NEW7:
    print(plain_len(t[2:]), "字  ", t[3:22])

lines = insert_after_section(lines, "宏观政策", NEW3)
lines = insert_after_section(lines, "科技创新", NEW5)
lines = insert_after_section(lines, "公司新闻", NEW7)
io.open(P, "w", encoding="utf-8").write("\n".join(lines))

txt = io.open(P, encoding="utf-8").read()
print("正文条目数：", len(re.findall(r"^- \*\*", txt, flags=re.M)))