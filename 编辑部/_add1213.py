# -*- coding: utf-8 -*-
p = "05_归档/2026-12/新闻早报_2026-12-13.md"
s = open(p, encoding="utf-8").read()
item = "- **我国首个国家级陆相页岩油示范区累计产油突破700万吨**：据中国石油12月12日消息，新疆吉木萨尔国家级陆相页岩油示范区累计产油突破700万吨，标志我国陆相页岩油开发迈入稳定规模产出新阶段，为国家能源安全再添支撑。（来源：[东方财富](https://finance.eastmoney.com/a/202612133954271242.html)｜发布：12月13日07:12）\n"
anchor = "- **南水北调、水利等重大工程持续发挥效益**"
lines = s.split("\n")
out = []
inserted = False
for ln in lines:
    out.append(ln)
    if ln.startswith(anchor):
        # 在该条及随后的空行后插入
        pass
# 用整条匹配：找到该条后紧接的空行处插入
idx = None
for i, ln in enumerate(out):
    if ln.startswith(anchor):
        idx = i + 1  # 后面通常是空行
        break
if idx is not None:
    # idx 处可能为空行，插到空行后
    if idx < len(out) and out[idx].strip() == "":
        idx += 1
    out.insert(idx, item.rstrip("\n"))
    s = "\n".join(out)
    # 更新链接数 29 -> 30（文末声明）
    s = s.replace("29条唯一链接", "30条唯一链接")
    open(p, "w", encoding="utf-8").write(s)
    print("inserted at line", idx)
else:
    print("ANCHOR NOT FOUND")
