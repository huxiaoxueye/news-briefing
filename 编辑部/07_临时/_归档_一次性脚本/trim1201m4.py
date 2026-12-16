# -*- coding: utf-8 -*-
import io, re
p = r'C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-01.md'
lines = io.open(p, encoding='utf-8').read().split('\n')

new_bodies = {
 '12月1日临近上午收盘':
  '12月1日临近上午收盘，房地产板块直线拉升，万科A涨停报3.15元、成交额10.41亿元、换手率3.54%，H股万科企业同步涨13.30%。华远控股、深物业A、新大正涨停，滨江集团涨5.24%、新城控股涨4.72%。中证内地地产主题指数半日涨3.92%。国泰海通认为重点城市销售去化面积首超土地购置面积，行业报表出清已兑现；中证800地产指数PB仅0.5倍，低于近10年约98%时间区间。',
 '万科A涨停的触发点表面':
  '万科A涨停的触发点表面是前11月百强房企销售、拿地降幅双双收窄，但资金真正交易的是行业格局重构——高杠杆房企退出后，存活龙头的土储质量、融资渠道与交付能力被重新定价，中证800地产指数PB仅0.5倍、低于近十年98%时间区间，提供了估值锚。可操作判断在于政策向三四线延伸后（郑州、青岛已出细则，超30城跟进）的执行力度，以及房企现金流能否接住现房销售的回款节奏。拿地总额仍同比降16.8%，投资端并未转向。属本报观察。',
}
hit = 0
out = []
for line in lines:
    if line.startswith('- **') and '（来源' in line:
        idx = line.find('**', 3)
        head, rest = line[:idx+2], line[idx+2:]
        body_now = re.sub(r'^[：:]', '', rest.split('（来源')[0])
        tail = '（来源' + rest.split('（来源', 1)[1]
        for anc, nb in new_bodies.items():
            if anc in body_now:
                out.append(head + '：' + nb + tail); hit += 1; break
        else:
            out.append(line)
    else:
        out.append(line)
io.open(p, 'w', encoding='utf-8').write('\n'.join(out))
print('hit', hit)
for line in '\n'.join(out).split('\n'):
    if line.startswith('- **') and '（来源' in line:
        b = re.sub(r'^- \*\*[^*]*\*\*[：:]', '', line.split('（来源')[0])
        if len(b) > 200:
            print('STILL', len(b), b[:40])