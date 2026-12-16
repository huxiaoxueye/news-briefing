# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻午报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

old = "公司披露已收到纳斯达克工作人员认定函，认定其不再满足上市规则第5550(a)(2)条持续上市要求（每股最低买入价1美元）。公司称将申请听证以争取继续上市。（来源：[华夏时报·东方财富](https://finance.eastmoney.com/a/202612073948730828.html)｜12月7日09:46）"
new = "公司披露已收到纳斯达克工作人员认定函，认定其不再满足上市规则第5550(a)(2)条持续上市要求（每股最低买入价1美元）。7日上午贾跃亭在投资者周报中回应称，已按期向纳斯达克提交听证申请。（来源：[财闻·东方财富](https://finance.eastmoney.com/a/202612073948783723.html)｜12月7日11:49）"
if old not in s:
    print("MISS1")
s = s.replace(old, new)

old2 = "双方已按协议执行，目前产能可满足供货需求。同期公司称参股中科触曼布局柔性触感材料，相关材料仍处研发阶段。"
new2 = "双方已按协议开展量产准备，后续将视订单需求扩产。同期公司称参股中科触曼布局柔性触感材料，相关材料仍处研发阶段。"
if old2 not in s:
    print("MISS2")
s = s.replace(old2, new2)
s = s.replace("（来源：[南方财经网·东方财富](https://finance.eastmoney.com/a/202612073948760460.html)｜12月7日10:56）",
              "（来源：[南方财经网·东方财富](https://finance.eastmoney.com/a/202612073948760460.html)｜12月7日10:56；[投资者关系记录](https://finance.eastmoney.com/a/202612073948784033.html)｜12月7日11:50）")

anchor = "- **今创集团拟2.19亿元收购常赛电气42.5%股权"
add = "- **山东路桥子公司预中标32.54亿元高速项目**：公司公告称，子公司山东省路桥集团被确定为G9911济南都市圈环线高速南环段控制性工程施工一标段第一中标候选人，预期中标价32.54亿元。目前尚处公示期，能否最终中标并签约存在不确定性。（来源：[界面新闻·东方财富](https://finance.eastmoney.com/a/202612073948784537.html)｜12月7日11:48）\n\n"
if anchor in s:
    s = s.replace(anchor, add + anchor, 1)
else:
    print("MISS3")

anchor2 = "- **海达股份与隆基绿能签订光伏卡扣短边框长期采购协议"
add2 = "- **容百科技襄阳一期20万吨钠电正极材料一体化项目开工**：公司12月7日发布消息称，项目将打通“矿产冶炼—基础化工—前驱体原料—正极材料”全产业链，依托襄阳资源与能耗配套降低单位成本。（来源：[上海证券报·东方财富](https://finance.eastmoney.com/a/202612073948783390.html)｜12月7日11:46）\n\n"
if anchor2 in s:
    s = s.replace(anchor2, add2 + anchor2, 1)
else:
    print("MISS4")

io.open(p, "w", encoding="utf-8").write(s)
print("ok")