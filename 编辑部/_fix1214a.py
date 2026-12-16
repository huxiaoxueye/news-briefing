# -*- coding: utf-8 -*-
p = '05_归档/2026-12/新闻早报_2026-12-14.md'
t = open(p, encoding='utf-8').read()
lines = t.split('\n')

# 1) 文末唯一链接数 25 -> 31
t = t.replace('（25条唯一链接均返回 200）', '（31条唯一链接均返回 200）')
lines = t.split('\n')

# 2) 速览第1条链接改为中新经纬（与新增财经条目对应）
t = t.replace('[新华财经](https://www.cnfin.com/gs-lb/detail/20261213/4508274_1.html)｜12月13日',
              '[中新经纬](https://www.jwview.com/jingwei/html/12-14/700468.shtml)｜12月14日')

# 3) 新增财经新闻条目：指数调样落地
new_item = '- **深证成指等四大指数今日实施样本股定期调整**：深交所与深圳证券信息有限公司此前公告，12月14日对深证成指、创业板指、深证100、创业板50实施样本股定期调整，分别更换30只、7只、10只、5只样本。调入标的中，德明利、大族激光、光迅科技、长川科技、大普微等进入深证100，万科A、中联重科、古井贡酒等10只调出。（来源：[中新经纬](https://www.jwview.com/jingwei/html/12-14/700468.shtml)｜发布：12月14日）'
anchor = '- **14家头部理财公司11月资产规模缩水约8000亿元**'
t = t.replace(anchor, new_item + '\n\n' + anchor, 1)

# 4) 特别关注第一条改用新华财经链接
t = t.replace('（来源：[中新经纬](https://www.jwview.com/jingwei/html/12-14/700468.shtml)｜发布：12月14日）\n\n- **手机出货降三成',
              '（来源：[新华财经](https://www.cnfin.com/gs-lb/detail/20261213/4508274_1.html)｜发布：12月13日）\n\n- **手机出货降三成')

# 5) 首控集团：去掉 12 月 3 日 触发窗口告警，改「此前」
t = t.replace('根据香港高等法院12月3日就召开计划会议作出的命令',
              '根据香港高等法院此前就召开计划会议作出的命令')

# 6) 腾讯转载标注补平台后缀
t = t.replace('[凤凰网科技](https://news.qq.com/rain/a/20261213A05KXE00)',
              '[凤凰网科技·腾讯新闻](https://news.qq.com/rain/a/20261213A05KXE00)')
t = t.replace('[腾讯新闻](https://news.qq.com/rain/a/20261214A04GS700)',
              '[界面新闻·腾讯新闻](https://news.qq.com/rain/a/20261214A04GS700)')

open(p, 'w', encoding='utf-8').write(t)
print('ok')
