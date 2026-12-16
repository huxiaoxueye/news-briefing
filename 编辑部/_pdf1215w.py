# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, '.')
import cnfeed as C
from datetime import datetime

def clean(s):
    return re.sub(r'<[^>]+>', '', s or '').replace('&nbsp;', ' ').strip()

kws = ['源杰科技','利尔化学','行云科技','神州数码','南亚新材','宇树科技','百利天恒',
       '天玛智控','华秦科技','中国中冶','震裕科技','长信科技','中旗新材','天准科技',
       '东方电气','高新兴','禾盛新材','西部创业','涪陵榨菜','敏芯股份']
targets = {
 '源杰科技':['订单','采购'],'利尔化学':['转让'],'行云科技':['回购'],'神州数码':['销售合同','中标'],
 '南亚新材':['覆铜板','投建'],'宇树科技':['现金管理'],'百利天恒':['突破性','创新药','临床试验'],
 '天玛智控':['五八智能','摘牌'],'华秦科技':['科技创新债'],'中国中冶':['新签'],
 '震裕科技':['电池结构件'],'长信科技':['增持'],'中旗新材':['光刻机','异常波动'],
 '天准科技':['逝世','控制权'],'东方电气':['转让','挂牌'],'高新兴':['创联','收购'],
 '禾盛新材':['熠知'],'西部创业':['南部铁路','增资'],'涪陵榨菜':['魔芋'],'敏芯股份':['发行'],
}
for kw in kws:
    try:
        d = C._post({'searchkey': kw, 'pageNum': 1})
    except Exception as e:
        print(kw, 'ERR', e); continue
    got = False
    for x in (d.get('announcements') or []):
        t = clean(x.get('announcementTitle'))
        ts = x.get('announcementTime')
        try:
            dt = datetime.fromtimestamp(int(ts)/1000).strftime('%Y-%m-%d')
        except Exception:
            dt = '?'
        if dt not in ('2026-12-15','2026-12-16'):
            continue
        if any(w in t for w in targets.get(kw, [])):
            print('%s|%s|%s|%s' % (kw, dt, t[:50], C.PDF_BASE + x.get('adjunctUrl','')))
            got = True
            break
    if not got:
        print(kw + '| 无精确命中')
