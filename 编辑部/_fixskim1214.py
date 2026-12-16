# -*- coding: utf-8 -*-
import io
p='05_归档/2026-12/新闻午报_2026-12-14.md'
lines=io.open(p,encoding='utf-8').read().split('\n')
out=[]
for ln in lines:
    if ln.startswith('1. **OpenAI发布GPT-6.3 Astra'):
        ln='1. **OpenAI发布GPT-6.3 Astra：原生音视频理解、持久推理最长24小时，付费额度提升3倍。** API价格不变。（[IT时代网·网易号](https://www.163.com/dy/article/LE3CSD1205527PMU.html)｜12月14日）'
    out.append(ln)
io.open(p,'w',encoding='utf-8').write('\n'.join(out))
print('done')
