import re, zlib, sys

path = sys.argv[1]
d = open(path, 'rb').read()

# collect objects
objs = {}
for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj(.*?)endobj', d, re.S):
    objs[int(m.group(1))] = m.group(3)

def get_stream(body):
    m = re.search(rb'stream\r?\n(.*?)endstream', body, re.S)
    if not m:
        return None
    raw = m.group(1)
    try:
        return zlib.decompress(raw)
    except Exception:
        return raw

# build tounicode maps per font resource name
cmap = {}
for num, body in objs.items():
    if b'/ToUnicode' in body:
        ref = re.search(rb'/ToUnicode\s+(\d+)\s+0\s+R', body)
        name = re.search(rb'/BaseFont\s*/([#\w\+\-\.]+)', body)
        if ref:
            t = get_stream(objs.get(int(ref.group(1)), b''))
            if not t:
                continue
            m = {}
            for blk in re.finditer(rb'beginbfchar(.*?)endbfchar', t, re.S):
                for a, b in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk.group(1)):
                    try:
                        m[int(a, 16)] = bytes.fromhex(b.decode()).decode('utf-16-be', 'ignore')
                    except Exception:
                        pass
            for blk in re.finditer(rb'beginbfrange(.*?)endbfrange', t, re.S):
                for lo, hi, dst in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk.group(1)):
                    lo_i, hi_i = int(lo, 16), int(hi, 16)
                    base = int(dst, 16)
                    for k in range(lo_i, min(hi_i, lo_i + 400) + 1):
                        try:
                            m[k] = chr(base + (k - lo_i))
                        except Exception:
                            pass
            cmap[num] = m

# map font resource names (/FT14) to object numbers via page resources
fontname2obj = {}
for num, body in objs.items():
    for nm, ref in re.findall(rb'/(FT\d+)\s+(\d+)\s+0\s+R', body):
        fontname2obj[nm.decode()] = int(ref)

# fallback: if a font object has no name mapping, attach by order of appearance
out = []
for num in sorted(objs):
    body = objs[num]
    if b'stream' not in body:
        continue
    s = get_stream(body)
    if not s or b'Tj' not in s and b'TJ' not in s:
        continue
    cur = None
    for tm in re.finditer(rb'/(FT\d+)\s+[\d\.]+\s+Tf|(<([0-9A-Fa-f]+)>)\s*Tj|\[(.*?)\]\s*TJ', s, re.S):
        if tm.group(1):
            cur = cmap.get(fontname2obj.get(tm.group(1).decode(), -1), {})
        elif tm.group(3):
            h = tm.group(3)
            ch = None
            if cur:
                ch = cur.get(int(h, 16))
            out.append(ch if ch else '')
        elif tm.group(4):
            for h in re.findall(rb'<([0-9A-Fa-f]+)>', tm.group(4)):
                ch = cur.get(int(h, 16)) if cur else None
                out.append(ch if ch else '')

txt = ''.join(out)
txt = re.sub(r'\s+', ' ', txt)
print(txt[:6000])
