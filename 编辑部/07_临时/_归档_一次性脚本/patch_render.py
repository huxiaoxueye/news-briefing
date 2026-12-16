# -*- coding: utf-8 -*-
import io

p = 'render_article.py'
s = io.open(p, encoding='utf-8').read()

old = '    fm = re.search(r"\\n\\*(.+?)\\*\\s*$", tail_md, flags=re.S)'
new = (
    '    # 只认「最后一段斜体声明」：中途的 *…* 小注（如市场传闻节的免责小字）\n'
    '    # 曾在 re.S 下被 .+? 一路跨行吞到文末，把后面几节原文整段塞进 <footer>\n'
    '    # （2026-12-02 早报线上故障）。故禁止跨空行、禁止跨 `## ` 标题。\n'
    '    fm = re.search(r"\\n\\*((?:(?!\\n\\s*\\n)(?!\\n#{1,6} ).)+)\\*\\s*$", tail_md, flags=re.S)'
)
assert old in s, 'footer regex not found'
s = s.replace(old, new)

old2 = (
    '    md = re.sub(r"(?:\\s*\\n\\s*-{3,}\\s*)+\\s*\\n\\s*\\*[^*\\n].*?本简报.*?\\*\\s*$",\n'
    '                "\\n", md.rstrip(), flags=re.S)'
)
new2 = (
    '    # 同样禁止跨空行／跨标题，避免把中途小注当成文末声明整段截掉\n'
    '    md = re.sub(r"(?:\\s*\\n\\s*-{3,}\\s*)+\\s*\\n\\s*\\*(?:(?!\\n\\s*\\n)(?!\\n#{1,6} ).)+?本简报"\n'
    '                r"(?:(?!\\n\\s*\\n)(?!\\n#{1,6} ).)*?\\*\\s*$",\n'
    '                "\\n", md.rstrip(), flags=re.S)'
)
assert old2 in s, 'parse_sections regex not found'
s = s.replace(old2, new2)

io.open(p, 'w', encoding='utf-8').write(s)
print('patched ok')