# -*- coding: utf-8 -*-
p = "05_归档/2026-12/新闻早报_2026-12-13.md"
s = open(p, encoding="utf-8").read()

# 速览第1条 73->≤70：删"将于""领导人"
s = s.replace(
    "1. **习近平将于12月13日至16日赴美出席G20领导人第二十一次峰会**，围绕\"促进经济增长和繁荣\"发表重要讲话，系2013年以来第12次出席或主持峰会。",
    "1. **习近平12月13日至16日赴美出席G20第二十一次峰会**，围绕\"促进经济增长和繁荣\"发表重要讲话，系2013年以来第12次出席或主持。")

# 速览第7条 71->≤70：删"全球首个"
s = s.replace(
    "7. **天翼AI开源全球首个AI原生技能编译器ASC**，头部技能总Token降75%、耗时降71%；商汤开源数字人模型SenseNova Realita。",
    "7. **天翼AI开源AI原生技能编译器ASC**，头部技能总Token降75%、耗时降71%；商汤开源数字人模型SenseNova Realita。")

# 速览第2条来源名对应 cnstock=中国证券网
s = s.replace(
    "（[东方财富](https://www.cnstock.com/commonDetail/842068)｜12月12日22:24）",
    "（[中国证券网](https://www.cnstock.com/commonDetail/842068)｜12月12日22:24）", 1)
# 速览第3条来源名对应 paper.people.com.cn=人民日报海外版
s = s.replace(
    "（[东方财富](https://paper.people.com.cn/rmrbhwb/pc/content/202612/12/content_30196054.html)｜12月12日22:37）",
    "（[人民日报海外版](https://paper.people.com.cn/rmrbhwb/pc/content/202612/12/content_30196054.html)｜12月12日22:37）", 1)

# 正文宏观政策：财政部条来源名对应
s = s.replace(
    "（来源：[东方财富](https://www.cnstock.com/commonDetail/842068)｜发布：12月12日22:24）",
    "（来源：[中国证券网](https://www.cnstock.com/commonDetail/842068)｜发布：12月12日22:24）")
# 正文宏观政策：八部门条来源名对应
s = s.replace(
    "（来源：[东方财富](https://paper.people.com.cn/rmrbhwb/pc/content/202612/12/content_30196054.html)｜发布：12月12日22:37）",
    "（来源：[人民日报海外版](https://paper.people.com.cn/rmrbhwb/pc/content/202612/12/content_30196054.html)｜发布：12月12日22:37）")
# 正文家庭教育规划来源名对应 gov.cn
s = s.replace(
    "（来源：[中国政府网](https://www.gov.cn/lianbo/202612/content_7088576.htm)｜发布：12月13日05:50）",
    "（来源：[中国政府网](https://www.gov.cn/lianbo/202612/content_7088576.htm)｜发布：12月12日）")

# 文末声明：写具体窗口区间 + 填唯一链接数
old = "*本期严格执行早报时间窗口（平日为前一日18:00至当日08:00、周一为上周五21:00至当日08:00，以发布／见报时间为准），窗口外条目已剔除；每条新闻来源均附可点击原文链接，全部链接成稿前已完成 GET 验活（N条唯一链接均返回 200）。本简报仅供参考，不构成投资建议。*"
new = "*本期严格执行早报时间窗口（平日为前一日18:00至当日08:00、周一为上周五21:00至当日08:00，以发布／见报时间为准），本期窗口为2026年12月12日18:00—12月13日08:00，窗口外条目已剔除；每条新闻来源均附可点击原文链接，全部链接成稿前已完成 GET 验活（PLACEHOLDER_UNIQUE条唯一链接均返回 200）。本简报仅供参考，不构成投资建议。*"
s = s.replace(old, new)

open(p, "w", encoding="utf-8").write(s)
print("fix2 done")
