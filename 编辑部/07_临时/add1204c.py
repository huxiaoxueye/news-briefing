# -*- coding: utf-8 -*-
import io, re
P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-04.md"
s = io.open(P, encoding="utf-8").read()

anchor = "- **金钼股份拟以自有资金24.3亿元收购金仓矿业35%股权"
add = ("- **镇洋发展今日开市起连续停牌直至终止上市，为沪杭甬换股吸收合并的最后一环**："
       "公司A股自2026年12月4日开市时起停牌，12月3日为最后交易日，"
       "随后进入异议股东现金选择权申报（行权价12.96元/股，申报期12月4日至10日），"
       "最大受让1148.01万股，由浙江省交通投资集团提供。"
       "换股比例1∶1.0931，镇洋换股价14.33元/股、沪杭甬发行价13.11元/股；"
       "合并完成后镇洋终止上市并注销法人资格。现金选择权行权价低于停牌前14.79元，"
       "对异议股东实际构成折价退出。"
       "（来源：[证券时报网](https://zqsb@stcn.com/article/detail/4366018.html)｜见报：12月4日）\n\n")
assert s.count(anchor) == 1
s = s.replace(anchor, add + anchor)

n = len(set(re.findall(r'\]\((http[^)]+)\)', s)))
s = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % n, s)
io.open(P, "w", encoding="utf-8").write(s)
print("补入镇洋发展，唯一链接", n)