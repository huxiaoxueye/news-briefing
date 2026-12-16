# -*- coding: utf-8 -*-
import io,re
p='05_归档/2026-12/新闻午报_2026-12-14.md'
lines=io.open(p,encoding='utf-8').read().split('\n')
out=[]
for ln in lines:
    # 速览第1条换163专文源
    if ln.startswith('1. **OpenAI发布GPT-6.3 Astra'):
        ln='1. **OpenAI发布GPT-6.3 Astra：原生音视频理解、持久推理最长24小时，付费额度提升3倍。** API价格维持不变，上下文窗口达105万token。（[IT时代网·网易号](https://www.163.com/dy/article/LE3CSD1205527PMU.html)｜12月14日）'
    # 正文GPT Astra条换源+压缩
    elif ln.startswith('- **OpenAI发布GPT-6.3 Astra：原生音视频理解'):
        ln='- **OpenAI发布GPT-6.3 Astra：原生音视频理解、持久推理最长24小时**：OpenAI推出旗舰模型GPT-6.3 Astra，首次原生理解音频与视频，增强编程与视觉设计能力，并在Codex等推出可连续自主工作、部分超一天的持久模式。基准测试Terminal-Bench 4.1得分67.3%，代码迁移基准创89.6%新高；API价格不变，上下文窗口105万token，付费用户额度提升至上一代3倍。（来源：[IT时代网·网易号](https://www.163.com/dy/article/LE3CSD1205527PMU.html)｜发布：12月14日）'
    # 华为昇腾条删除（汇编页NO.2，无独立专文）
    elif ln.startswith('- **华为昇腾打通Kimi K3.1'):
        continue
    # A股午盘压缩
    elif ln.startswith('- **A股午盘三大指数集体上涨'):
        ln='- **A股午盘三大指数集体上涨，汽车、电网、钢铁领涨**：12月14日上午A股高开后震荡整理。截至11:30午盘，沪指涨0.03%报3630.10点，深成指涨0.72%报10761.06点，创业板指涨0.32%报2324.44点，科创50跌1.16%报1332.27点，北证50涨1.25%报820.93点；半日成交9913亿元，超3400只个股上涨，汽车、电网设备、钢铁板块领涨。（来源：[金融界](https://stock.jrj.com.cn/2026/12/14113359489095.shtml)｜发布：12月14日11:30）'
    # 人形机器人压缩
    elif ln.startswith('- **人形机器人概念爆发'):
        ln='- **人形机器人概念爆发，精锻科技20%涨停、多股封板**：12月14日早盘人形机器人板块强势，精锻科技20%涨停，浙江荣泰、华培动力、五洲新春、华新精科、嘉立创等涨停。消息面上，特斯拉预计Optimus人形机器人2027年四季度前后规模化生产，目标年产能100万台；Counterpoint预计2026年全球出货超3.8万台。（来源：[东方财富](https://finance.eastmoney.com/a/202612143954562569.html)｜发布：12月14日11:45）'
    # 特别关注压缩
    elif ln.startswith('- **GPT-6.3 Astra引爆'):
        ln='- **GPT-6.3 Astra引爆"物理AI"主线：模型迭代与产业共振**：OpenAI发布GPT-6.3 Astra并强化物理世界理解能力，机构看好物理AI产业。受此催化，14日上午A股机器人板块亢奋，精锻科技20%涨停，五洲新春、华新精科等多股封板，港股物理AI概念同步走强。产业侧，子午线光年完成亿元级种子轮融资，戴盟机器人半年累计融资约10亿元，客户名单现OpenAI、Meta。物理AI正形成"技术—资本—产业"闭环，但相关公司多处早期，量产兑现仍是观察重点。（来源：[东方财富](https://finance.eastmoney.com/a/202612143954513429.html)｜发布：12月14日10:09）'
    out.append(ln)
io.open(p,'w',encoding='utf-8').write('\n'.join(out))
print('done')
