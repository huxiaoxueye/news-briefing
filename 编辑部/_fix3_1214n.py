# -*- coding: utf-8 -*-
import io
p='05_归档/2026-12/新闻午报_2026-12-14.md'
lines=io.open(p,encoding='utf-8').read().split('\n')
out=[]
for ln in lines:
    if ln.startswith('- **OpenAI发布GPT-6.3 Astra：原生音视频理解'):
        ln='- **OpenAI发布GPT-6.3 Astra：原生音视频理解、持久推理最长24小时**：OpenAI推出旗舰模型GPT-6.3 Astra，首次原生理解音频与视频，增强编程与视觉设计能力，并推出可连续自主工作、部分超一天的持久模式。基准测试Terminal-Bench 4.1得分67.3%，代码迁移基准创89.6%新高；API价格不变，上下文窗口105万token，付费额度提升至上一代3倍。（来源：[IT时代网·网易号](https://www.163.com/dy/article/LE3CSD1205527PMU.html)｜发布：12月14日）'
    elif ln.startswith('- **GPT-6.3 Astra引爆'):
        ln='- **GPT-6.3 Astra引爆物理AI主线：模型迭代与产业共振**：OpenAI发布GPT-6.3 Astra并强化物理世界理解能力，机构看好物理AI产业。受此催化，14日上午A股机器人板块亢奋，精锻科技20%涨停，五洲新春、华新精科等封板，港股物理AI概念走强。产业侧，子午线光年完成亿元级种子轮融资，戴盟机器人半年累计融资约10亿元，客户名单现OpenAI、Meta。物理AI正形成技术—资本—产业闭环，但相关公司多处早期，量产兑现仍是观察重点。（来源：[东方财富](https://finance.eastmoney.com/a/202612143954513429.html)｜发布：12月14日10:09）'
    out.append(ln)
io.open(p,'w',encoding='utf-8').write('\n'.join(out))
print('done')
