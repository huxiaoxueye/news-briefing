import re
p = '07_临时/全天总结_2026-12-15.md'
t = open(p, encoding='utf-8').read()
lines = []
for ln in t.splitlines():
    s = ln.strip()
    if s.startswith('|') or s.startswith('>') or s.startswith('#') or s.startswith('---'):
        continue
    if not s or s.startswith('*本页'):
        continue
    s = s.replace('**', '').replace('`', '')
    lines.append(s)
body = '\n'.join(lines)
han = len(re.findall(r'[\u4e00-\u9fff]', body))
words = len(re.findall(r'[A-Za-z0-9_]+', body))
punct = len(re.findall(r'[，。；：、！？（）「」—…·]', body))
print('汉字', han, '英数词', words, '标点', punct)
print('严格口径', han + words + punct, '常用口径', han + words)
