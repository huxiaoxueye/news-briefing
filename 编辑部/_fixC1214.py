# -*- coding: utf-8 -*-
import io
p='05_归档/2026-12/新闻午报_2026-12-14.md'
lines=io.open(p,encoding='utf-8').read().split('\n')
out=[]
for ln in lines:
    if ln.startswith('- **丽尚国潮获元明控股要约收购'):
        ln='- **丽水国资要约收购丽尚国潮，最高耗资3.16亿元、表决权或升至45.46%**：据巨潮披露的要约收购报告书，浙江元明控股拟以4.15元/股收购丽尚国潮7613.35万股（占总股本10%）。收购前元明控股直接持股25.31%，叠加红楼集团委托表决权合计35.46%；要约完成后持股比例最高至35.31%、对应表决权45.46%，本次收购方背后为丽水国资。（来源：[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-14/1225723229.PDF)｜发布：12月14日）'
    out.append(ln)
io.open(p,'w',encoding='utf-8').write('\n'.join(out))
print('done')
