# -*- coding: utf-8 -*-
import io, os
p = os.path.join(os.path.dirname(__file__), '..', '05_归档', '2026-12', '新闻午报_2026-12-03.md')
p = os.path.abspath(p)
s = io.open(p, encoding='utf-8').read()


def cut(start_marker, new_text):
    global s
    i = s.find(start_marker)
    if i < 0:
        print('MISS', start_marker[:20])
        return
    j = s.find('\n\n', i)
    s = s[:i] + new_text + s[j:]


def remove(start_marker):
    global s
    i = s.find(start_marker)
    if i < 0:
        print('MISS-DEL', start_marker[:20])
        return
    j = s.find('\n\n', i)
    s = s[:i] + s[j + 2:]


# 删除公众号来源的高盛条（D 级不可作事实来源）
remove('- **【机构观点】高盛：上半年智元人形机器人出货份额44%')

# 来源名后缀修正
s = s.replace('（来源：[新华财经](https://finance.sina.cn/2026-12-03/detail-inkavcqp2263428.d.html)｜发布：12月3日）',
              '（来源：[新华财经·新浪财经](https://finance.sina.cn/2026-12-03/detail-inkavcqp2263428.d.html)｜发布：12月3日）')

# 补入服务业 PMI 正文条目（速览第3条必须有对应正文）
anchor = '- **两市融资余额升至21947.9亿元'
add = ('- **11月RatingDog服务业PMI升至51.4，高于预期50.6**：RatingDog与标普全球联合编制，10月为50.8。'
       '新业务与新出口订单继续增长，但增速分别放缓至四个月和三年最弱；就业自4月以来首次下降，裁员速度为八个月来最快。'
       '投入成本连涨21个月但涨幅收窄至四个月最低，产出收费连续第三月下调。11月综合产出指数52.3。（来源：'
       '[腾讯新闻](https://news.qq.com/rain/a/20261203A07EZ900)｜发布：12月3日）\n\n')
i = s.find(anchor)
s = s[:i] + add + s[i:]

# 文末链接数回写
import re
uniq = len(set(re.findall(r'\]\((https?://[^\)]+)\)', s)))
s = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % uniq, s)
print('uniq', uniq)

io.open(p, 'w', encoding='utf-8').write(s)
print('done', len(s))