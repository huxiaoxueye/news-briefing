# -*- coding: utf-8 -*-
import re
p = '05_归档/2026-12/新闻早报_2026-12-14.md'
lines = open(p, encoding='utf-8').read().split('\n')
new = '- **200余名密码学者联名致信OpenAI与Anthropic，要求恢复密码学研究访问**：12月11日，一封致两家公司的公开信发布，截至13日联署者超200人。此前Anthropic更新Claude用户政策，禁止模型回答密码学相关数学问题，OpenAI亦增设类似限制。学者称限制削弱其测试加密系统的能力，要求向合格研究人员恢复访问。（来源：[凤凰网科技](https://news.qq.com/rain/a/20261213A05KXE00)｜发布：12月13日）'
hit = 0
for i, ln in enumerate(lines):
    if ln.startswith('- **200余名密码学者联名致信'):
        print('OLD LEN', len(ln))
        lines[i] = new
        hit += 1
open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('replaced', hit, 'new len', len(new))
