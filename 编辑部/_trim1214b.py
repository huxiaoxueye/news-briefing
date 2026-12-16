# -*- coding: utf-8 -*-
p = '05_归档/2026-12/新闻早报_2026-12-14.md'
t = open(p, encoding='utf-8').read()
reps = [
("国产品牌出货1620.1万部，下降30.3%，占比77.5%，智能手机出货1986.1万部、下降30.9%。",
 "国产品牌出货1620.1万部，下降30.3%，占比77.5%。"),
("当地时间12月11日，一封致OpenAI与Anthropic的公开信发布，截至13日联署者超200人，包括2015年图灵奖得主、公钥密码学先驱Martin Hellman。此前Anthropic更新Claude用户政策，禁止模型回答密码学相关数学问题，OpenAI亦增设类似限制。学者称，限制削弱其测试互联网加密系统的能力，要求向合格研究人员而非普通公众恢复访问。",
 "当地时间12月11日，一封致OpenAI与Anthropic的公开信发布，截至13日联署者超200人，含2015年图灵奖得主Martin Hellman。此前Anthropic更新Claude用户政策，禁止模型回答密码学相关数学问题，OpenAI亦增设类似限制。学者称限制削弱其测试加密系统的能力，要求向合格研究人员恢复访问。"),
]
for a, b in reps:
    if a not in t:
        print('MISS:', a[:30])
    t = t.replace(a, b)
open(p, 'w', encoding='utf-8').write(t)
print('done')
