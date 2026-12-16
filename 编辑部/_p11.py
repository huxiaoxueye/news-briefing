import io, json
d = json.load(io.open('_e11t.json', encoding='utf-8'))
items = d if isinstance(d, list) else d.get('items', [])
for x in items:
    t = x.get('title') or ''
    if '智谱' in t or '日本国债' in t or '午间涨停复盘' in t:
        print('---')
        print(x.get('time'), x.get('src_name'), x.get('level'))
        print(t)
        print(x.get('url'))
        print((x.get('summary') or '')[:400])
