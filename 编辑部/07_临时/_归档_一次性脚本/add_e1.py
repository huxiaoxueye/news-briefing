import io
p = '05_归档/2026-12/新闻晚报_2026-12-02.md'
s = io.open(p, encoding='utf-8').read()

edu = "- **中办、国办印发《关于深入推进基础教育高质量发展的意见》，部署5方面17项重点任务**：12月2日发布。目标为到2030年九年义务教育优质均衡水平显著提升、免费教育范围稳步扩大、普通高中学位供给持续增加，到2035年高质量基础教育体系全面建成。文件提出探索延长义务教育年限、提高公办幼儿园占比、有序推进中考改革、稳慎推进人工智能应用，并将技工学校纳入高中阶段教育。（来源：[中国政府网](https://www.gov.cn/zhengce/202612/content_7087837.htm)｜发布：12月2日）\n\n"

anchor = "- **住建部等九部门印发“人工智能+城市治理”行动意见"
if anchor not in s:
    print('MISS edu anchor')
s = s.replace(anchor, edu + anchor, 1)

us = "\n- **美股盘前AI半导体板块普跌，纳指期货跌0.95%、AMD跌8.40%**：12月2日盘前，英伟达跌2.70%、台积电跌3.54%、博通跌5.41%、美光科技跌5.96%、英特尔跌5.64%、迈威尔科技跌6.03%，三倍做多半导体ETF跌15.33%；光通信股Lumentum跌5.38%、Coherent跌9.57%。苹果逆势涨0.51%，微软涨0.25%。WTI原油涨1.13%报87.39美元、布伦特涨1.09%报95.82美元。（来源：[每日经济新闻](https://www.nbd.com.cn/articles/2026-12-02/4665816.html)｜发布：12月2日）\n"

anchor2 = "\n---\n\n## 七、公司新闻"
if anchor2 not in s:
    print('MISS us anchor')
s = s.replace(anchor2, us + anchor2, 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('done')