# -*- coding: utf-8 -*-
import io
p='05_归档/2026-12/新闻午报_2026-12-14.md'
lines=io.open(p,encoding='utf-8').read().split('\n')
out=[]
for ln in lines:
    if ln.startswith('- **OpenAI发布GPT-6.3 Astra：原生音视频理解'):
        ln='- **OpenAI发布GPT-6.3 Astra：原生音视频理解、持久推理最长24小时**：OpenAI推出旗舰模型GPT-6.3 Astra，首次原生理解音频与视频，增强编程与视觉设计能力，并推出可连续自主工作、部分超一天的持久模式。基准测试Terminal-Bench 4.1得分67.3%，代码迁移基准创89.6%新高；API价格不变，上下文窗口达105万token。（来源：[IT时代网·网易号](https://www.163.com/dy/article/LE3CSD1205527PMU.html)｜发布：12月14日）'
    out.append(ln)
io.open(p,'w',encoding='utf-8').write('\n'.join(out))
print('done')
