# -*- coding: utf-8 -*-
import io,re
p='05_归档/2026-12/新闻午报_2026-12-14.md'
s=io.open(p,encoding='utf-8').read()
# 1) 科技创新节：在子午线条后补LPG船
anchor='- **通用物理AI公司子午线获亿元级种子轮融资**'
lpganchor='\n\n- **全球首艘智能型LPG船完成海上航行试验，将择日命名交付**：据中国船舶集团消息，搭载其七〇四研究所自主研制的智能航行、远程控制和智能能效三大系统的3795立方米LPG运输船"长龙39"号完成海上航行试验。该船为常温全压式LPG专用运输船，船长100米、型宽15.8米，可航行国际无限航区，还可载运氯乙烷等特种化工货品，由环球造船（扬州）建造。（来源：[东方财富](https://finance.eastmoney.com/a/202612143954522444.html)｜发布：12月14日10:24）'
# 找到子午线条整行末尾
idx=s.find(anchor)
if idx>=0:
    end=s.find('\n',idx)
    s=s[:end]+lpganchor+s[end:]
    print('LPG added')
else:
    print('LPG anchor MISS')
# 2) 公司新闻节：在丰盛控股条后补蔚来
anchor2='- **丰盛控股拟出售南高齿约50.05%股权'
nioanchor='\n- **蔚来全国建成10054座充换电站，累计换电超1.3亿次**：据蔚来消息，12月14日NIO Power 10站上线。截至当日，蔚来全国累计建成10054座充换电站，其中换电站4374座、充电站5680座、充电桩33207根，累计提供超1.3亿次换电服务。（来源：[东方财富](https://finance.eastmoney.com/a/202612143954465131.html)｜发布：12月14日09:06）'
idx2=s.find(anchor2)
if idx2>=0:
    end2=s.find('\n',idx2)
    s=s[:end2]+nioanchor+s[end2:]
    print('NIO added')
else:
    print('NIO anchor MISS')
# 3) 更新文末链接数
U=len(set(re.findall(r'\]\((https?://[^)]+)\)',s)))
s=re.sub(r'（\d+条唯一链接均返回', '（%d条唯一链接均返回'%U, s)
io.open(p,'w',encoding='utf-8').write(s)
print('unique links:',U)
