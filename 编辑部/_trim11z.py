# -*- coding: utf-8 -*-
import io, re
P = '05_归档/2026-12/新闻午报_2026-12-11.md'
s = io.open(P, encoding='utf-8').read()

old_start = '- **智谱中标天津武清区级MaaS平台项目'
i = s.index(old_start)
j = s.index('\n', i)
new = ('- **智谱中标天津武清区级MaaS平台项目，投标报价1.496亿元列第一中标候选人**：'
       '天津市武清区数据产业发展有限公司"词元工厂MaaS平台"项目候选人公示12月10日结束，北京智谱华章排名第一。'
       '项目含区级MaaS平台开发及AI教育普惠服务、科创人才培养等模块，是模型厂商从卖API转向承接政务系统集成的新路径。'
       '（来源：[东方财富](https://finance.eastmoney.com/a/202612113953332321.html)｜发布：12月11日12:11）')
s = s[:i] + new + s[j:]
io.open(P, 'w', encoding='utf-8').write(s)

line = [l for l in s.split('\n') if l.startswith('- **智谱')][0]
plain = re.sub(r'（来源：.*', '', line).replace('- **', '', 1)
print('纯正文（含标题）字数', len(plain))
