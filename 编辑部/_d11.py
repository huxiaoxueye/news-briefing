import io, json, re
d = json.load(io.open('_e11t.json', encoding='utf-8'))
items = d if isinstance(d, list) else d.get('items', [])
s = io.open('05_归档/2026-12/新闻午报_2026-12-11.md', encoding='utf-8').read()
have = set(re.findall(r'\]\((https?://[^)]+)\)', s))
print('总数', len(items), '稿中唯一链接', len(have))
new = [x for x in items if x.get('url') not in have]
print('未进稿', len(new))
for x in new[:45]:
    print(x.get('time'), '|', x.get('src_name'), '|', (x.get('title') or '')[:70])
