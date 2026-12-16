import urllib.request, sys, subprocess, os
ids = {
 '恒尚节能': 'http://static.cninfo.com.cn/finalpage/2026-12-15/1225726653.PDF',
 '天承科技': 'http://static.cninfo.com.cn/finalpage/2026-12-15/1225726522.PDF',
 '江山股份': 'http://static.cninfo.com.cn/finalpage/2026-12-15/1225725335.PDF',
 '海天精工': 'http://static.cninfo.com.cn/finalpage/2026-12-15/1225723431.PDF',
 '东莞控股': 'http://static.cninfo.com.cn/finalpage/2026-12-15/1225725142.PDF',
 '海南矿业': 'http://static.cninfo.com.cn/finalpage/2026-12-15/1225726572.PDF',
}
for k, u in ids.items():
    p = f'_p1215_{k}.pdf'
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
        print(out[:900])
    except Exception as e:
        print(k, 'PARSE FAIL', e)
