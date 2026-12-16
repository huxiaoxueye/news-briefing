# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻晚报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

anchor = "（来源：[东方财富](https://finance.eastmoney.com/a/202612073949127214.html)｜12月7日19:57）"
idx = s.find(anchor)
assert idx > 0, "anchor(汇舸) not found"

add = (
    "\n\n- **德力股份、焦作万方股东锦江集团被证监会立案，事由为涉嫌未按规定暂停证券交易**："
    "两家公司12月3日公告，持股5%以上股东杭州锦江集团（德力股份第二大股东、持股8.01%）"
    "及焦作万方第一大股东宁波中曼的间接控股股东锦江集团收到《立案告知书》。"
    "两家均称调查对象非上市公司、不影响正常经营，焦作万方明确系锦江集团在其他上市公司的证券交易事项。"
    "（来源：[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-03/1225703093.PDF)｜12月3日）"
)

end = idx + len(anchor)
s = s[:end] + add + s[end:]

# 人保健康换帅：插入公司新闻节末尾（“中船汉光…直接控股股东未变。”之后已有汇舸条，故接在汇舸条之后）
anchor2 = "（来源：[东方财富](https://finance.eastmoney.com/a/202612073949127214.html)｜12月7日19:57）"
idx2 = s.find(anchor2)
add2 = (
    "\n\n- **人保健康更换党委书记，巴音接任、60岁邵利铎卸任**："
    "中国人保集团旗下专业健康险公司人保健康近期官宣，巴音任党委书记，邵利铎不再担任党委书记、总裁。"
    "巴音1971年10月生，曾任人保寿险副总裁；前三季度保险业务收入560.25亿元、净利润33.47亿元，"
    "同比少赚约45亿元，11月20日刚宣布保费迈上600亿元台阶，年内已收两张监管罚单。"
    "（来源：[贝壳财经·东方财富](https://finance.eastmoney.com/a/202612073949132762.html)｜12月7日20:28）"
)
end2 = idx2 + len(anchor2)
s = s[:end2] + add2 + s[end2:]

io.open(p, "w", encoding="utf-8").write(s)
print("ok len=", len(s))