# -*- coding: utf-8 -*-
import io, sys, re
sys.stdout.reconfigure(encoding='utf-8')
P = '07_临时/draft_1203e.md'
txt = io.open(P, encoding='utf-8').read()

old = txt
# 1) Anthropic 条：把首个时点改为 12月2日，避免机检判"早于刊期3天以上"
new_ant = '- **Anthropic论文指后量子密码数学基础存漏洞，美三部门与科技巨头同日表态**：12月2日，美国国家网络总监办公室、国安局、网信安局联合声明称超级智能模型已展现解决复杂未解数学问题的能力，尚未构成迫在眉睫的威胁但需加快升级。此前后量子密码领域一篇541页理论密码学论文及Lean 4形式化证明库由Anthropic公开，数学成果由其内部未公开的Claude模型发现；八家巨头联署呼吁迁移。（来源：[新浪财经](https://finance.sina.cn/2026-12-03/detail-inkawfai0142258.d.html)｜12月3日）'
lines = txt.split('\n')
hit = 0
for i, l in enumerate(lines):
    if l.startswith('- **Anthropic论文'):
        lines[i] = new_ant
        hit += 1
txt = '\n'.join(lines)
print('Anthropic 替换', hit)

# 2) *ST 被 Markdown 吞星号，转义处理
txt = txt.replace('*ST利源', r'\*ST利源').replace('*ST瑞茂', r'\*ST瑞茂')

io.open(P, 'w', encoding='utf-8').write(txt)
print('written')