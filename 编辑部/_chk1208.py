# -*- coding: utf-8 -*-
import io, re
p = '05_归档/2026-12/新闻午报_2026-12-08.md'
s = io.open(p, encoding='utf-8').read()
lines = s.split('\n')
# 速览 8 条
speed = [l for l in lines if re.match(r'^\d+\. \*\*', l)]
body = s[s.find('## 二、'):]
kw = [('3632.99', '沪指'), ('49.8万亿', '外贸'), ('1855亿', '逆回购'), ('售电公司信用评价', '能源局'),
      ('HappyWan', '阿里'), ('250架', '商飞'), ('AI智能体', '联盟'), ('艾森科特', '以色列')]
print('速览条数:', len(speed))
for k, name in kw:
    in_speed = any(k in l for l in speed)
    in_body = k in body
    print(('OK ' if (in_speed and in_body) else '!! '), name, k, '速览' if in_speed else '—', '正文' if in_body else '—')
