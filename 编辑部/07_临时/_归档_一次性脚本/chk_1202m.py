import re
p = "C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-02.md"
s = open(p, encoding='utf-8').read()
secs = re.split(r"\n## ", s)
names = [x.split("\n")[0].strip() for x in secs[1:]]
print("节数", len(names), names)

body = "\n## ".join(secs[2:])  # 二节之后
keys = ["沪指", "7060亿", "生物制造", "新一代通信网", "昇腾950DT", "稀土永磁", "日韩", "伊朗"]
for k in keys:
    print(k, "->", body.count(k), "次")
print("---- 各节条数 ----")
for i, x in enumerate(secs[1:], 1):
    n = len(re.findall(r"^\s*[-*]\s+", x, flags=re.M)) if i > 1 else len(re.findall(r"^\d+\.\s+", x, flags=re.M))
    print(i, names[i-1], n)