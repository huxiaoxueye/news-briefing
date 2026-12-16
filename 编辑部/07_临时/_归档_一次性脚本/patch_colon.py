# -*- coding: utf-8 -*-
import io

p = 'render_article.py'
s = io.open(p, encoding='utf-8').read()

old = '''            if hm:
                head = hm.group(1).strip()
                rest = hm.group(2).strip()
            else:
                head, rest = "", raw'''

new = '''            if hm:
                head = hm.group(1).strip()
                rest = hm.group(2).strip()
                # 剥掉标题与正文之间的分隔冒号。「**标题**：正文」是常用写法，
                # 但 head 已单独成行，段首再留一个「：」就是多余的（2026-12-02
                # 读者反馈：文章页正文段首全是冒号）。
                rest = re.sub(r"^[：:]\\s*", "", rest)
            else:
                head, rest = "", raw'''

assert old in s, 'head/rest split not found'
s = s.replace(old, new)

io.open(p, 'w', encoding='utf-8').write(s)
print('patched colon')