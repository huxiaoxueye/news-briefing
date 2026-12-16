import io
p = '07_临时/draft_1202e.md'
s = io.open(p, encoding='utf-8').read()
s = s.replace('（35条唯一链接均返回 200）', '（36条唯一链接均返回 200）')
old = "同日央行开展7060亿元隔夜逆回购、对冲1.897万亿元到期，单日净回笼11910亿元；隔夜Shibor下行1.3个基点报1.272%，7天期降至1.297%、创2009年8月以来新低。同业活期降息影响仍在发酵。"
new = "同日央行开展7060亿元隔夜逆回购、对冲1.897万亿元到期，单日净回笼11910亿元；7天期Shibor降至1.297%、创2009年8月以来新低。同业活期降息影响仍在发酵。"
if old not in s:
    print('MISS')
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('done')