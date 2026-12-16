# -*- coding: utf-8 -*-
import io
p = '07_临时/日复盘卡_2026-12.md'
s = io.open(p, encoding='utf-8').read()

old_frag = '判为不守时——与 12-06 晚报同一定论：重推成功不等于准时，通道失败也算迟到）**'
new_frag = ('**用户 21:12 发来消息激活会话后 `--finish --force-duplicate` 一次重推成功（HTTP 200，3.1s），'
            '`--status` 返回码 0，台账「finish 21:12:23（共 1 次），此前失败 2 次，迟 12 分 23 秒」。'
            '判为不守时——与 12-06 晚报同一定论：重推成功不等于准时，通道失败也算迟到）**')
assert old_frag in s
s = s.replace(old_frag, new_frag)
io.open(p, 'w', encoding='utf-8').write(s)
print([l[:260] for l in s.split('\n') if '2026-12-08 晚报' in l])