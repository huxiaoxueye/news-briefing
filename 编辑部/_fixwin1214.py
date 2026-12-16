# -*- coding: utf-8 -*-
import io
p='05_归档/2026-12/新闻午报_2026-12-14.md'
s=io.open(p,encoding='utf-8').read()
s=s.replace('竞争性招标时间为11:05—11:35。','竞争性招标安排在11:05开始。')
io.open(p,'w',encoding='utf-8').write(s)
print('done')
