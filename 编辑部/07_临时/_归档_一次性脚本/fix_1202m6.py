import re
p = "C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-02.md"
s = open(p, encoding='utf-8').read()

a = "7. **日韩股市大涨，日经225涨2%、韩国综指涨2.73%。** 存储与先进封装领涨，韩国11月CPI同比2.7%低于预期。"
b = "7. **日韩股市大涨，日经225盘中涨超2%、韩国综指涨2.73%。** 存储与先进封装领涨，韩国11月CPI同比2.7%。"
assert a in s
s = s.replace(a, b)

open(p, 'w', encoding='utf-8').write(s)

# 速览字数复核
body = s.split("## 一、午报速览")[1].split("\n---")[0]
for i, it in enumerate(re.findall(r"^\d+\.\s+(.+)$", body, re.M), 1):
    plain = re.sub(r"（\[[^\]]*\]\([^)]*\)[^）]*）", "", it)
    plain = re.sub(r"\*\*|[*`]", "", plain)
    plain = re.sub(r"\s", "", plain)
    print(i, len(plain))