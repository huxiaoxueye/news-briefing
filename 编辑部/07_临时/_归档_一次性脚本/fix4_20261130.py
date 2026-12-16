# -*- coding: utf-8 -*-
import io
p = r'C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md'
s = io.open(p, encoding='utf-8').read()
a = "人民党得票率约32.5%、工人社会党28.9%、呼声党16%。桑切斯29日晚致电费霍承认败选。若联合组阁，将是1975年以来极右翼首次进入西班牙中央政府。"
b = "人民党得票率约32.5%、工人社会党28.9%、呼声党16%。桑切斯29日晚致电费霍承认败选。若联合组阁，将是1975年以来极右翼首次入阁。"
print(a in s)
s = s.replace(a, b)
io.open(p, 'w', encoding='utf-8').write(s)