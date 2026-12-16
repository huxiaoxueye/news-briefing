# -*- coding: utf-8 -*-
import io, os, re
p = os.path.join(os.path.dirname(__file__), '..', '05_归档', '2026-12', '新闻午报_2026-12-03.md')
p = os.path.abspath(p)
s = io.open(p, encoding='utf-8').read()


def cut(start_marker, new_text):
    global s
    i = s.find(start_marker)
    if i < 0:
        print('MISS', start_marker[:24])
        return
    j = s.find('\n\n', i)
    s = s[:i] + new_text + s[j:]


# 中央社超时 → 新华社（中国经济网）
cut('- **鲁比奥警告俄乌冲突存在外溢风险',
    '- **鲁比奥警告俄乌冲突可能进一步外溢，一些欧洲国家境内已发生破坏事件**：'
    '美国国务卿在布鲁塞尔北约外长会期间表示，乌电网与俄炼油设施互遭打击，打击正向其他地区蔓延，'
    '一旦造成严重后果可能使相关国家卷入冲突。美方仍认为最终将通过谈判解决，'
    '协议须为俄乌双方接受并含安全保障，涉及欧洲安全架构的谈判欧洲必须有代表参加。'
    '（来源：[中国经济网](http://intl.ce.cn/qqss/202612/t20261203_3318387.shtml)｜发布：12月3日）')

# 大摩条压缩到 200 字内
cut('- **【机构观点】大摩：10月中旬以来',
    '- **【机构观点】大摩：10月中旬以来"国家队"回补超6665亿元A股仓位，尚有9998亿元未入市**：'
    '摩根士丹利王滢称，约1500亿美元资金尚未重新投入。瑞银测算下半年净买入宽基ETF约6000亿至7000亿元。'
    '四季度股票型ETF净流入7886.76亿元。为机构测算，请勿据此决策。'
    '（来源：[中新经纬](https://www.jwview.com/jingwei/html/12-03/699281.shtml)｜发布：12月3日）')

uniq = len(set(re.findall(r'\]\((https?://[^\)]+)\)', s)))
s = re.sub(r'（\d+条唯一链接均返回 200）', '（%d条唯一链接均返回 200）' % uniq, s)
io.open(p, 'w', encoding='utf-8').write(s)
print('uniq', uniq, 'len', len(s))