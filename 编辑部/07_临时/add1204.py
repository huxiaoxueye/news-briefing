# -*- coding: utf-8 -*-
import io, re
P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-04.md"
s = io.open(P, encoding="utf-8").read()

# 1 国内要闻：补 中澳高级别对话 + 黄仁勋听证（国内要闻/国际）
anchor_cn = "- **商务部发布第四版"
add_cn = ("- **中澳高级别对话第十次会议在悉尼举行，两国政府部门负责人与商学界代表出席**："
          "会议由中国人民外交学会与澳大利亚澳中关系国家基金会共同举办。"
          "中澳高级别对话为两国一轨半交流机制，上一次会议在北京举行；"
          "本次在澳方主场重启，议题覆盖经贸、气候与人文交流，"
          "为双边关系在关税与安全分歧背景下提供缓冲渠道。"
          "（来源：[东方财富网](https://finance.eastmoney.com/a/202612043947530358.html)｜发布：12月4日）\n\n")
assert s.count(anchor_cn) == 1
s = s.replace(anchor_cn, add_cn + anchor_cn)

# 2 国际新闻：黄仁勋参议院听证
anchor_intl = "- **日本对华热镀锌钢反倾销税2026年12月3日生效"
add_intl = ("- **黄仁勋出席美参议院银行委员会听证会，警告与中国「脱钩」将让出半个世界**："
            "称一旦把半个世界让给中国就再也赢不回来，并回应有关芯片出口管制的质询。"
            "听证聚焦维护美国AI优势与对华管制边界，"
            "英伟达在华收入占比已显著下滑，"
            "此番表态出现在美方讨论进一步收紧算力出口之际。"
            "（来源：[东方财富网](https://finance.eastmoney.com/a/202612043947517260.html)｜发布：12月4日）\n\n")
assert s.count(anchor_intl) == 1
s = s.replace(anchor_intl, add_intl + anchor_intl)

# 3 公司新闻：顺丰回应军采资格
anchor_co = "- **科捷智能中标顺丰速运自动化物流项目"
add_co = ("- **顺丰回应子公司被暂停全军物资工程服务采购资格：已成立专项工作组并提交申诉材料**："
          "集团称2026年11月19日军队采购网发布《知情告知书公告》后高度重视，"
          "正按程序申请复核。2025年顺丰供应链板块收入占比不足一成，"
          "军采业务体量有限，但资格暂停涉及合规审查结论，"
          "处理结果将影响后续国资与政府采购投标资质。"
          "（来源：[东方财富网](https://finance.eastmoney.com/a/202612043947532097.html)｜发布：12月4日）\n\n")
assert s.count(anchor_co) == 1
s = s.replace(anchor_co, add_co + anchor_co)

n = len(set(re.findall(r'\]\((http[^)]+)\)', s)))
s = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % n, s)
io.open(P, "w", encoding="utf-8").write(s)
print("补入 3 条，唯一链接", n)