# -*- coding: utf-8 -*-
import io, re
p = r'C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-01.md'
lines = io.open(p, encoding='utf-8').read().split('\n')

FIX = {
 '财新11月制造业PMI报51.6':
  ('财新11月制造业PMI报51.6',
   '标普全球编制的财新中国制造业PMI由10月52.0降至51.6，略高于预期51.5，连续12个月位于荣枯线上方，创2021年中以来最长扩张纪录。新订单连续18个月增长但增速为8月以来最低；新出口订单增速降至四个月低点，企业反映外需疲弱与人民币升值压力；就业自5月首次下降，裁员速度为近一年最快。出厂价格连续第二个月下调，折让幅度近一年最大。'),
 '地产行情主线已从销售放量换成供给出清':
  ('地产主线已从销售放量换成供给出清',
   '万科A涨停表面由前11月百强房企销售、拿地降幅双双收窄触发，但资金真正交易的是行业格局重构——高杠杆房企退出后，存活龙头的土储质量、融资渠道与交付能力被重新定价，中证800地产指数PB仅0.5倍、低于近十年98%时间区间，提供了估值锚。可操作判断在于政策向三四线延伸后（郑州、青岛已出细则，超30城跟进）的执行力度，以及房企现金流能否接住现房销售的回款节奏。拿地总额仍同比降16.8%，投资端并未转向。属本报观察。'),
}
hit = 0
out = []
for line in lines:
    m = re.match(r'- \*\*(.+?)\*\*([：:])(.*)$', line)
    if m and '（来源' in line:
        title, body_src = m.group(1), m.group(3)
        body, tail = body_src.split('（来源', 1)
        tail = '（来源' + tail
        for anc, (nt, nb) in FIX.items():
            if anc in title:
                out.append('- **%s**：%s%s' % (nt, nb, tail)); hit += 1; break
        else:
            out.append(line)
    else:
        out.append(line)
io.open(p, 'w', encoding='utf-8').write('\n'.join(out))
print('hit', hit)
for line in '\n'.join(out).split('\n'):
    m = re.match(r'- \*\*(.+?)\*\*[：:](.*)$', line)
    if m and '（来源' in line:
        b = m.group(2).split('（来源')[0]
        tot = len(m.group(1)) + len(b)
        if tot > 200:
            print('STILL', tot, m.group(1)[:34])