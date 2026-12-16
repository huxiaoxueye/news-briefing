# -*- coding: utf-8 -*-
p = '05_归档/2026-12/新闻早报_2026-12-14.md'
lines = open(p, encoding='utf-8').read().split('\n')
new = '- **晶华微拟被罚没1.52亿元，今日停牌、15日起变更为"*ST晶华"**：因涉嫌欺诈发行及定期报告信息披露违法，证监会拟对公司罚款约1.1亿元，实控人吕汉泉拟罚2300万元并处10年证券市场禁入，公司及责任人合计拟罚没约1.52亿元。股票12月14日停牌一天，12月15日起被实施退市风险警示、简称变更为"*ST晶华"；同日*ST岭南及配套转债终止上市。（来源：[北京商报·新浪财经](https://finance.sina.com.cn/jjxw/2026-12-14/doc-inkczkyw4349780.shtml)｜发布：12月14日01:39）'
hit = 0
for i, ln in enumerate(lines):
    if ln.startswith('- **晶华微今日停牌'):
        lines[i] = new
        hit += 1
open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('replaced', hit)
