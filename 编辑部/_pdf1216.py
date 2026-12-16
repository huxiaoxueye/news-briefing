import urllib.request, sys, subprocess, os
ids = {
 '长鑫1': 'http://static.cninfo.com.cn/finalpage/2026-12-16/1225729053.PDF',
 '倍轻松': 'http://static.cninfo.com.cn/finalpage/2026-12-16/1225729017.PDF',
 '盟升': 'http://static.cninfo.com.cn/finalpage/2026-12-16/1225729019.PDF',
 '协鑫集成': 'http://static.cninfo.com.cn/finalpage/2026-12-16/1225728698.PDF',
 '协鑫能科': 'http://static.cninfo.com.cn/finalpage/2026-12-16/1225728766.PDF',
}
for k, u in ids.items():
    p = f'_p1216_{k}.pdf'
    if not os.path.exists(p):
        try:
            req = urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
            open(p,'wb').write(urllib.request.urlopen(req, timeout=20).read())
        except Exception as e:
            print(k, 'DOWNLOAD FAIL', e); continue
    try:
        out = subprocess.check_output([sys.executable, '_pdftext.py', p], timeout=60).decode('utf-8', 'ignore')
        out = ' '.join(out.split())
        print('=====', k, len(out))
        print(out[:1300])
    except Exception as e:
        print(k, 'PARSE FAIL', e)
