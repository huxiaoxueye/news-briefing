# -*- coding: utf-8 -*-
import io, sys, re
sys.stdout.reconfigure(encoding='utf-8')
P = '07_临时/draft_1203e.md'
L = io.open(P, encoding='utf-8').read().split('\n')

R = {}
R[89] = '- **Anthropic论文指后量子密码数学基础存漏洞，美三部门与八家科技巨头同日表态**：11月30日Anthropic公开四篇合计541页理论密码学论文及Lean 4形式化证明库，数学成果由其内部未公开的Claude模型发现。12月2日，美国国家网络总监办公室、国安局、网信安局联合声明称超级智能模型已展现解决复杂未解数学问题的能力，评估认为尚未构成迫在眉睫的威胁但需加快升级；八家科技巨头联署呼吁迁移。（来源：[新浪财经](https://finance.sina.cn/2026-12-03/detail-inkawfai0142258.d.html)｜发布：12月3日）'

R[99] = '- **AWS发布Ergo开源权重模型与Trainium3SR推理芯片，Ergo为1.1万亿参数MoE**：re:Invent大会披露，Ergo每次推理仅激活550亿参数，上下文100万token，在Trainium3上输出超400 token/秒，输入定价1美元/百万token、输出3美元；配双芯方案可达2200 token/秒。权重已在Hugging Face开放。（来源：[SegmentFault](https://segmentfault.com/a/1190000048441476)｜发布：12月3日）'

for ln, txt in R.items():
    assert L[ln-1].startswith('- **'), (ln, L[ln-1][:30])
    L[ln-1] = txt
io.open(P, 'w', encoding='utf-8').write('\n'.join(L))

# 复测
body = '\n'.join(L)
sec = None
for i, l in enumerate(L):
    if l.startswith('## '):
        sec = re.sub(r'^##\s*[一二三四五六七八九十]+[、.]\s*', '', l).strip()
    m = re.match(r'^\s*[-*]\s+(.+)$', l)
    if m:
        it = m.group(1)
        p = re.sub(r'[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]', '', it)
        p = re.sub(r'[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]', '', p)
        p = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', p)
        p = re.sub(r'\*\*|__|[*`>]', '', p)
        c = len(re.sub(r'\s', '', p))
        cap = 250 if sec == '特别关注' else 200
        if c > cap:
            print('OVER', i+1, sec, c)