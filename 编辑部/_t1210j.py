# -*- coding: utf-8 -*-
import io
p = '05_归档/2026-12/新闻午报_2026-12-10.md'
s = io.open(p, encoding='utf-8').read()

anchor = "- **文远知行发布升级版Robobus LQR"
assert anchor in s

Q1 = '\u201c'  # 左双引号
Q2 = '\u201d'  # 右双引号

new = ("- **宇树科技王兴兴：具身智能" + Q1 + "GPT时刻" + Q2 + "基本接近临界点，看好太空算力**："
       "12月10日在杭州举办国际人工智能开放创新会议上，宇树科技创始人、董事长兼CEO王兴兴表示，"
       "具身智能机器人的" + Q1 + "GPT时刻" + Q2 + "已基本接近临界点，最直接的证据是海外头部几家大模型公司在机器人领域大规模投入。"
       "他同时表示个人非常看好太空算力，认为其意义在于让人类文明真正变成星际文明，而不仅是解决算力本身。"
       "此为公司高管公开表态，具体时点未经第三方验证。"
       "（来源：[东方财富](https://finance.eastmoney.com/a/202612103952163561.html)｜12月10日11:46）\n\n")

s = s.replace(anchor, new + anchor)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')