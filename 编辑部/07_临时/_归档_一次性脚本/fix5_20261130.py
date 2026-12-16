# -*- coding: utf-8 -*-
import io
p = r'C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md'
s = io.open(p, encoding='utf-8').read()
s = s.replace('39条唯一链接', '41条唯一链接')
s = s.replace('工业级3D打印正由研发打样向批量生产延伸，应用深入航空航天、能源、医疗与汽车；消费级设备与耗材同步扩张。',
              '工业级3D打印由研发打样向批量生产延伸，应用深入航空航天、能源、医疗与汽车。')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')