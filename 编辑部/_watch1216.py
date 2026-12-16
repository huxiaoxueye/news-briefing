# -*- coding: utf-8 -*-
import json, subprocess, sys, time, os
seen = set()
log = open('_n1216_watch.txt', 'a', encoding='utf-8')
end = time.time() + 21 * 60  # ~21 min
while time.time() < end:
    try:
        out = subprocess.check_output([sys.executable, 'emfeed.py', '--kind', '早报', '--source', '快讯', '--limit', '40', '--json'],
                                      stderr=subprocess.DEVNULL, timeout=60).decode('utf-8', 'ignore')
        d = json.loads(out)
        for i in d.get('items', []):
            if i['time'] > '2026-12-16 07:30:00' and i['url'] not in seen:
                seen.add(i['url'])
                log.write('%s | %s | %s\n' % (i['time'][11:19], i['title'], i['url']))
        log.flush()
    except Exception as e:
        log.write('ERR %s\n' % e); log.flush()
    time.sleep(100)
log.close()
