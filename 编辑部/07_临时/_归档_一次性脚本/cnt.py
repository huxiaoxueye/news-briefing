import re, sys
p = sys.argv[1]
t = open(p, encoding='utf-8').read()
secs = [(m.group(1), m.start()) for m in re.finditer(r'^## ([^#\n]+)$', t, re.M)]
for i, (name, st) in enumerate(secs):
    end = secs[i+1][1] if i+1 < len(secs) else len(t)
    seg = t[st:end]
    for m in re.finditer(r'^\s*[-*]\s+(.+)$', seg, re.M):
        it = m.group(1)
        plain = re.sub(r'[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]', '', it)
        plain = re.sub(r'[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]', '', plain)
        plain = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', plain)
        plain = re.sub(r'\*\*|__|[*`>]', '', plain)
        n = len(re.sub(r'\s', '', plain))
        cap = 250 if '特别关注' in name else 200
        flag = 'OVER' if n > cap else ('near' if n > cap*0.925 else '')
        if flag:
            print('%4d %-5s %-6s %s' % (n, flag, name[:5], it.replace('**', '')[:40]))