import io, json, re
d = json.load(io.open('_e11u.json', encoding='utf-8'))
items = d if isinstance(d, list) else d.get('items', [])
s = io.open('05_归档/2026-12/新闻午报_2026-12-11.md', encoding='utf-8').read()
have = set(re.findall(r'\]\((https?://[^)]+)\)', s))
new = [x for x in items if x.get('url') not in have]
print('总', len(items), '未进稿', len(new))
for x in new[:22]:
    print(x.get('time'), '|', (x.get('title') or '')[:64])
