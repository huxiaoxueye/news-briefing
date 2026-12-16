# -*- coding: utf-8 -*-
import io, re
P = '05_归档/2026-12/新闻午报_2026-12-11.md'
s = io.open(P, encoding='utf-8').read()

new = ('- **珞石机器人港股上市四个月后启动A股IPO辅导，国信证券任辅导机构**：'
       '公司于11月20日与国信证券签署辅导协议，12月7日在山东证监局完成辅导备案，'
       '计划2027年2—3月申请辅导验收。该公司7月9日在港交所挂牌，主营工业与协作机器人，'
       '销售增速放缓、盈利路径待验证是其港股破发后转道A股的主要背景。'
       '（来源：[东方财富](https://finance.eastmoney.com/a/202612113953332758.html)｜发布：12月11日12:02）\n')

anchor = '- **元创股份技术中心募投项目延期一年，前三季度净利下滑四成**'
i = s.index(anchor)
j = s.index('\n\n---', i)
s = s[:j] + '\n\n' + new.rstrip('\n') + s[j:]
s = s.replace('（69条唯一链接均返回 200）', '（70条唯一链接均返回 200）')
io.open(P, 'w', encoding='utf-8').write(s)

body = s.split('## 一、午报速览')[1]
print('正文条数', len(re.findall(r'^- \*\*', body, re.M)))
links = re.findall(r'\]\((https?://[^)]+)\)', s)
print('链接', len(links), '唯一', len(set(links)), '字数', len(s))
