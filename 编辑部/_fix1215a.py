# -*- coding: utf-8 -*-
p = '05_归档/2026-12/新闻早报_2026-12-15.md'
s = open(p, encoding='utf-8').read()

# 1. SSL -> http
s = s.replace('https://politics.people.com.cn/n1/2026/1215/c1024-40851294.html', 'http://politics.people.com.cn/n1/2026/1215/c1024-40851294.html')
s = s.replace('https://news.china.com.cn/2026-12/15/content_118814137.shtml', 'http://news.china.com.cn/2026-12/15/content_118814137.shtml')

# 5. 科创板日报 -> 财联社
s = s.replace('（[科创板日报](https://www.cls.cn/detail/2562072)｜12月15日）', '（[财联社](https://www.cls.cn/detail/2562072)｜12月15日）')
s = s.replace('（来源：[科创板日报](https://www.cls.cn/detail/2562072)｜发布：12月15日）', '（来源：[财联社](https://www.cls.cn/detail/2562072)｜发布：12月15日）')

# 6.
s = s.replace('（来源：[经济参考报](http://jjckb.xinhuanet.com', '（来源：[经济参考报·新华网](http://jjckb.xinhuanet.com')

# 8. 中际旭创 -> 财联社
s = s.replace('（来源：[中际旭创](https://www.zj-innolight.com/cn/newsinfo/236.html)｜发布：12月15日）', '（来源：[财联社](https://www.cls.cn/detail/2562073)｜发布：12月15日）')

# 7. 稳市 特别关注 source
s = s.replace('（来源：[上海证券报](https://www.stcn.com/article/detail/4380912.html)｜发布：12月14日）', '（来源：[上海证券报](https://paper.cnstock.com/html/2026-12/15/content_2301687.htm)｜发布：12月15日）')

# 速览第6条 trim
s = s.replace('DeepSeek发布V4.1-Flash-1214，首次披露由英伟达GPU与华为昇腾950DT联合训练。', 'DeepSeek发布V4.1-Flash-1214，披露由英伟达GPU与华为昇腾950DT联合训练。')

# 4. 特别关注第3条整条替换
old3_start = '- **英伟达创年内收盘新低：AI交易再校准**'
lines = s.split('\n')
for i, l in enumerate(lines):
    if l.startswith(old3_start):
        lines[i] = '- **英伟达创年内收盘新低：AI交易再校准**：美东时间12月14日，美股三大指数高开低走均收跌超1%，费城半导体指数跌超3%，英伟达跌逾3%创年内收盘新低，Meta跌超4%，微软跌超2%，特斯拉涨超3%，法拉第未来涨超20%。AI硬件与半导体成为抛售最集中方向，市场正从"叙事定价"转向对资本开支与盈利兑现的检验，甲骨文盘后财报超预期涨4%。（来源：[财联社·新浪财经](https://news.sina.com.cn/w/2026-12-15/doc-inkeeevv4370702.shtml)｜发布：12月15日）'
        break
s = '\n'.join(lines)
open(p, 'w', encoding='utf-8').write(s)
print('done', s.count('科创板日报'), s.count('zj-innolight'), s.count('stcn.com/article/detail/4380912'))
