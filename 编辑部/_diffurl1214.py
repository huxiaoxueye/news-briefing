# -*- coding: utf-8 -*-
import io,re
# 稿中所有URL
doc=io.open('05_归档/2026-12/新闻午报_2026-12-14.md',encoding='utf-8').read()
docurls=set(re.findall(r'\]\((https?://[^)]+)\)',doc))
# 全量快讯
lines=io.open('07_临时/win1214.txt',encoding='utf-8').read().split('\n')
not_in=[]
for ln in lines:
    parts=ln.split(' | ')
    if len(parts)<3: continue
    t=parts[0]; title=parts[1]; url=parts[2].strip()
    if url in docurls: continue
    # 过滤噪音
    if re.search(r'ETF|涨停|连板|融资余额|净流入|净申购|估值|重仓股|早参|早知道|盘前|避雷针|投资日历|集合竞价|竞价看|龙虎榜|两融|融资融券|换手率|资金流向|揭秘|均线|复盘|资金关注|ETF|基金|理财|债券申购',title): continue
    if re.search(r'高开|低开|异动|走强|拉升|走高|下挫|反弹|盘中|盘初|震荡|涨幅|跌幅|封板|触板',title): continue
    not_in.append((t,title,url))
print('未在稿中的实质条目:',len(not_in))
for t,title,url in not_in:
    print(t,'|',title[:52])
