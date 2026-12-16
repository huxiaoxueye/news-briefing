# -*- coding: utf-8 -*-
import io,re
p='05_归档/2026-12/新闻午报_2026-12-14.md'
s=io.open(p,encoding='utf-8').read()
# 财经新闻节：人民币中间价条后补港股午盘
anchor='- **人民币兑美元中间价报6.7057，上调31个基点**：'
hk='\n- **港股午盘集体上涨：恒指涨0.17%报22265.56点，恒生科技涨1.43%**：12月14日港股三大指数集体上涨。截至午间收盘，恒生指数涨0.17%报22265.56点，恒生科技指数涨1.43%，国企指数涨0.32%。科网股普涨，哔哩哔哩、小米、百度、网易涨超2%；汽车股强势，长城汽车涨超12%；光伏、内房股同步走高。（来源：[新浪财经](https://finance.sina.com.cn/stock/hkstock/marketalerts/2026-12-14/doc-inkeannr4672961.shtml)｜发布：12月14日12:02）'
idx=s.find(anchor)
if idx>=0:
    end=s.find('\n',idx)
    s=s[:end]+hk+s[end:]
    print('HK added')
else:
    print('HK anchor MISS')
# 更新文末链接数
U=len(set(re.findall(r'\]\((https?://[^)]+)\)',s)))
s=re.sub(r'（\d+条唯一链接均返回', '（%d条唯一链接均返回'%U, s)
io.open(p,'w',encoding='utf-8').write(s)
print('unique links:',U)
