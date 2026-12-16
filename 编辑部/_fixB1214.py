# -*- coding: utf-8 -*-
import io
p='05_归档/2026-12/新闻午报_2026-12-14.md'
lines=io.open(p,encoding='utf-8').read().split('\n')
out=[]
for ln in lines:
    # 速览1: 75-><70
    if ln.startswith('1. **OpenAI发布GPT-6.3 Astra'):
        ln='1. **OpenAI发布GPT-6.3 Astra：原生音视频理解、持久推理最长24小时，付费额度提升3倍。** API价格不变，上下文窗口105万token。（[IT时代网·网易号](https://www.163.com/dy/article/LE3CSD1205527PMU.html)｜12月14日）'
    # 速览3: 73-><70
    elif ln.startswith('3. **A股午盘三大指数集体上涨'):
        ln='3. **A股午盘集体上涨：沪指涨0.03%报3630.10点，深成指涨0.72%。** 创业板指涨0.32%，科创50跌1.16%，半日成交9913亿。（[金融界](https://stock.jrj.com.cn/2026/12/14113359489095.shtml)｜12月14日11:30）'
    # 速览7: 74-><70
    elif ln.startswith('7. **OpenAI在华首家实体公司'):
        ln='7. **OpenAI在华首家实体公司落户上海自贸区，注册资本50万元。** 奥链供应链由OAI International全资持股，布局软件开发与硬件销售。（[东方财富](https://finance.eastmoney.com/a/202612143954554169.html)｜12月14日11:24）'
    out.append(ln)
io.open(p,'w',encoding='utf-8').write('\n'.join(out))
print('done')
