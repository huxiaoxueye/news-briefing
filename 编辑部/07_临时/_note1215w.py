# -*- coding: utf-8 -*-
p = '日复盘卡_2026-12.md'
s = open(p, encoding='utf-8').read()
note = ('\n\n> **2026-12-15 晚报补记（21:01）**：站点 21:00 准点上线、线上回归全过；'
        '微信 finish 于 21:00:34／21:00:50 两次 ret -2 prepare failed（下行会话不活跃，本月第 N 次），'
        'status 返回码 8、读者未收到。两次重试即停手，未空跑 acquire。'
        '成稿／机检 A0B0／49 唯一链接全 200／站点全绿，唯微信未送达——'
        '守时记站点 1/1、微信待读者手机发消息激活会话后重推（重推成功亦按迟到计）。\n')
s = s.rstrip() + note
open(p, 'w', encoding='utf-8').write(s)
print('note added cleanly')
