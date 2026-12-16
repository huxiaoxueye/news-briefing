import sys, re, html, urllib.request, concurrent.futures

def get(u):
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        t = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', 'ignore')
    except Exception as e:
        return '=== %s\nERR %s' % (u, e)
    m = re.search(r'<title>(.*?)</title>', t, re.S)
    title = html.unescape(m.group(1)).strip() if m else 'N/A'
    b = re.sub(r'<script.*?</script>', '', t, flags=re.S)
    b = re.sub(r'<style.*?</style>', '', b, flags=re.S)
    b = re.sub(r'<[^>]+>', '\n', b)
    lines = [l.strip() for l in b.split('\n') if len(l.strip()) > 12]
    return '=== %s\nTITLE: %s\n%s' % (u, title, '\n'.join(lines[:28]))

urls = [l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    for r in ex.map(get, urls):
        print(r[:2000])
        print()