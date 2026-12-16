# -*- coding: utf-8 -*-
import io, re

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻晚报_2026-12-06.md"
t = io.open(p, encoding="utf-8").read()
lines = t.split("\n")

# ---- 1) 金通灵案：补入华西证券 20%、国海证券，改为三家并列 ----
old1 = "- **光大证券在金通灵虚假陈述案中被判承担3%连带赔偿责任，涉案7.75亿元**"
idx = [i for i, l in enumerate(lines) if l.startswith(old1)]
assert len(idx) == 1, "old1 %d" % len(idx)
newline1 = (
"- **金通灵特别代表人诉讼一审落判：华西证券承担20%、光大证券承担3%连带责任，合计赔付7.75亿元**："
"南京中院12月4日判决，金通灵原董事长季伟、大华会计师事务所就全部债务承担连带赔偿责任，"
"华西证券、国海证券、光大证券三家按过错程度承担部分连带责任，其中华西证券因在2020年定增项目中"
"未勤勉尽责被判20%、光大证券被判3%，案件受理费391.57万元按比例共同负担。"
"金通灵需赔付4.3万余名投资者7.75亿元，前期已先行赔付6.02亿元；本案为一审判决，原被告仍可上诉。"
"（来源：[东方财富](https://finance.eastmoney.com/a/202612063948570559.html)｜12月6日20:14；"
"[东方财富](https://finance.eastmoney.com/a/202612063948547444.html)｜12月6日16:50）"
)
lines[idx[0]] = newline1

# ---- 2) 阿联酋油轮：并置两方通报，不判定是否同一事件 ----
old2 = "- **伊朗军方称一艘油轮在霍尔木兹海峡以东海域触雷后起火**"
idx2 = [i for i, l in enumerate(lines) if l.startswith(old2)]
assert len(idx2) == 1, "old2 %d" % len(idx2)
newline2 = (
"- **一油轮在阿联酋豪尔费坎以东13海里处遭不明飞行物击中，伊朗军方另称一油轮触雷起火**："
"英国海上贸易行动办公室12月6日通报，该油轮锚泊期间被击中，船员全部安全、已完成人员清点，"
"未报告环境污染或其他环境影响，相关当局正展开调查，并提醒过往船舶提高警惕。"
"同日伊朗军方称一艘油轮在霍尔木兹海峡以东海域触雷后起火，伤亡与船载货物未披露。"
"两方通报均未说明是否为同一起事件。霍尔木兹海峡承担全球约两成海运原油，通行受阻将直接抬升运费与战争溢价。"
"（来源：[东方财富](https://finance.eastmoney.com/a/202612063948570819.html)｜12月6日20:26；"
"[东方财富](https://finance.eastmoney.com/a/202612063948561147.html)｜12月6日18:11）"
)
lines[idx2[0]] = newline2

t2 = "\n".join(lines)
urls = re.findall(r'https?://[^\s）\)\]"，。；]+', t2)
uniq = sorted(set(urls))
t2 = re.sub(r'（\d+ 条唯一链接均返回 200）', '（%d 条唯一链接均返回 200）' % len(uniq), t2)
io.open(p, "w", encoding="utf-8").write(t2)
print("OK", idx[0] + 1, idx2[0] + 1, "| uniq", len(uniq), "| total", len(urls))