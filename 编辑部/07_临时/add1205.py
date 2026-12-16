# -*- coding: utf-8 -*-
"""12-05 早报补录 5 条（差集确认的硬漏采）"""
import io, sys
sys.path.insert(0, r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部")
from textmetric import plain_len

P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-05.md"
lines = io.open(P, encoding="utf-8").read().split("\n")

# 新条目（带 "- " 前缀，按 12-04 教训）
NEW6 = [  # 插到「六、财经新闻」节末
    '- **前10个月服务进出口总额63993.9亿元、同比增8.7%，运输服务跃居第二大领域**：商务部数据，1—10月服务出口25217.7亿元、增14%，进口38776.2亿元、增5.5%，逆差13558.5亿元、同比缩小1086.6亿元。运输服务进出口14531.1亿元、增36.9%，超过其他商业服务成为第二大领域；知识密集型服务出口13487.8亿元、增10.9%，占服务出口53.5%，其中个人文化娱乐、保险和养老金服务出口分别增68.4%、54.2%。（来源：[人民日报](https://paper.people.com.cn/rmrbhwb/pc/content/202612/04/content_30194634.html)｜见报：12月4日）',
    '- **12月4日多只宽基ETF尾盘爆量，沪深300ETF华泰柏瑞单日成交158.9亿元**：较前一交易日增超5.4倍，收盘前10分钟成交超78亿元；沪深300ETF易方达成交75.13亿元、增超10.7倍，科创50ETF易方达110.57亿元、增近3.5倍，创业板ETF易方达190.24亿元。当日沪指跌1.24%、深证成指跌3.03%、创业板指跌4.48%，三市成交超2万亿元，近5100只个股下跌。9月28日至12月3日股票型ETF净流入8259.75亿元。（来源：[21经济网](https://www.21jingji.com/article/20261204/herald/0783c70fc3da739f42e7932a41f120ef.html)｜12月4日）',
    '- **多家地方性中小银行下调存款利率，江苏银行三年期由1.75%降至1.6%**：12月4日起，江苏银行北京地区三年期整存整取最高利率由1.75%调至1.6%，起存金额从5万元降至1万元，五年期由1.6%降至1.5%。辽宁振兴银行同日调整，三个月、半年期降至1.05%、1.20%，各降20个基点，一年期降至1.45%，二至五年期统一为1.55%。昌吉国民村镇银行、南京浦口靖发村镇银行、上海松江富明村镇银行此前已陆续下调。（来源：[新华财经](https://www.cnfin.com/yw-lb/detail/20261204/4504815_1.html)｜12月4日）',
]
NEW7 = [  # 插到「七、公司新闻」节末
    '- **贵州茅台中期分红每股派现25.60元、合计320.02亿元，创中期分红新高**：方案经11月26日董事会审议通过，以总股本12.50亿股计算，合计派现320.02亿元（含税），约占上半年归母净利润的72%。2024年、2025年中期分红均为300亿元。方案无需股东会审议。2001年上市以来累计现金分红达4331.48亿元，为股权募资的193倍，平均分红率63.82%。当日股价盘中重回1500元上方，总市值约1.88万亿元。（来源：[中国证券网](https://www.cnstock.com/commonDetail/838315)｜12月4日）',
    '- **广汽集团拟21.93亿元转让广汽商贸物流51%股权给中国物流集团，预计增利18.26亿元**：12月4日董事会审议通过，全资子公司广汽商贸按评估价转让标的公司51%股权，价格21.93亿元，最终以国资委备案评估结果为准。交易后标的不再纳入合并报表，公司仍间接持有49%。标的母公司所有者权益账面值25.10亿元、评估值43.00亿元，增值率71.31%。尚需国资监管审批与经营者集中申报。（来源：[上海证券报](https://paper.cnstock.com/html/2026-12/05/content_2298018.htm)｜见报：12月5日）',
]

out = []
for ln in lines:
    out.append(ln)

def insert_after_section(lines, sec_name, new_items):
    """在指定节最后一条之后插入"""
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
    # 从 end 往前找最后一个条目行
    last = None
    for j in range(end - 1, start, -1):
        if lines[j].startswith("- **"):
            last = j
            break
    if last is None:
        raise SystemExit("节内无条目 " + sec_name)
    return lines[:last + 1] + new_items + lines[last + 1:]

lines = insert_after_section(lines, "财经新闻", NEW6)
lines = insert_after_section(lines, "公司新闻", NEW7)
io.open(P, "w", encoding="utf-8").write("\n".join(lines))

for t in NEW6 + NEW7:
    print(plain_len(t[2:]), t[3:20])

# 核条目数
txt = io.open(P, encoding="utf-8").read()
import re
print("正文条目数：", len(re.findall(r"^- \*\*", txt, flags=re.M)))
print("速览条目数：", len(re.findall(r"^\d+\. \*\*", txt, flags=re.M)))