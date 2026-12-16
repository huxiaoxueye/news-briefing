# -*- coding: utf-8 -*-
"""等到准点 08:00:00 后立即执行 publish.py --finish。"""
import datetime
import subprocess
import sys
import time

TARGET = datetime.datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)

while True:
    now = datetime.datetime.now()
    left = (TARGET - now).total_seconds()
    if left <= 0:
        break
    time.sleep(min(left, 30))

print('[WAIT] 到达准点', datetime.datetime.now().strftime('%H:%M:%S'), flush=True)

r = subprocess.run(
    [sys.executable, 'publish.py', '05_归档/2026-11/新闻早报_2026-11-30.md', '--finish'],
    cwd=r'C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部',
    capture_output=True, text=True, encoding='utf-8', errors='replace',
)
print(r.stdout)
if r.stderr:
    print('--- STDERR ---')
    print(r.stderr)
print('[EXIT]', r.returncode, datetime.datetime.now().strftime('%H:%M:%S'), flush=True)