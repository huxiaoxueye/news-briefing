# -*- coding: utf-8 -*-
import io, re

P = '05_归档/2026-12/新闻午报_2026-12-11.md'
s = io.open(P, encoding='utf-8').read()

new = ('- **智谱中标天津武清区级MaaS平台项目，投标报价1.496亿元位列第一中标候选人**：'
       '天津市武清区数据产业发展有限公司"词元工厂MaaS平台和应用建设项目"中标候选人公示于12月10日结束，'
       '北京智谱华章科技股份有限公司排名第一。项目含区级模型即服务（MaaS）平台开发建设，'
       '以及AI教育普惠服务、人工智能科创一体化人才培养等模块。政务与教育场景按平台建设整体采购，'
       '是大模型厂商从卖API转向承接系统集成的新路径。'
       '（来源：[东方财富](https://finance.eastmoney.com/a/202612113953332321.html)｜发布：12月11日12:11）\n')

anchor = '- **IBM称量子业务十年内潜在年收入达300亿美元，后量子密码迁移提速**'
i = s.index(anchor)
j = s.index('\n\n---', i)
s = s[:j] + '\n\n' + new.rstrip('\n') + s[j:]

io.open(P, 'w', encoding='utf-8').write(s)

body = s.split('## 一、午报速览')[1]
n_body = len(re.findall(r'^- \*\*', body, re.M))
links = re.findall(r'\]\((https?://[^)]+)\)', s)
print('正文条数', n_body, '链接', len(links), '唯一', len(set(links)), '字数', len(s))
print('智谱出现', s.count('智谱'))
