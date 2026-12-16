# -*- coding: utf-8 -*-
p = '05_归档/2026-12/新闻早报_2026-12-14.md'
t = open(p, encoding='utf-8').read()
a = "当地时间12月11日，一封致OpenAI与Anthropic的公开信发布，截至13日联署者超200人，含2015年图灵奖得主Martin Hellman。"
b = "12月11日，一封致OpenAI与Anthropic的公开信发布，截至13日联署者已超200人，包括图灵奖得主Martin Hellman。"
if a in t:
    t = t.replace(a, b)
else:
    print('MISS body')
a2 = "学者称限制削弱其测试加密系统的能力，要求向合格研究人员恢复访问。"
b2 = "学者称限制削弱其测试加密系统的能力，要求向合格研究人员恢复访问。"
open(p, 'w', encoding='utf-8').write(t)
print('ok')
