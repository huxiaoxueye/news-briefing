# -*- coding: utf-8 -*-
p = "05_归档/2026-12/新闻早报_2026-12-13.md"
s = open(p, encoding="utf-8").read()
item = "- **伊朗称在布什尔以南击落一架美军MQ-9无人机**：当地时间12日，伊朗伊斯兰革命卫队宣布一架美军MQ-9无人机被识别、拦截并击落，事件发生时该无人机侵入伊朗布什尔以南领空。伊方警告领空是武装力量\"红线\"，任何侵犯将遭防空反击。（来源：[央视新闻](https://ysxw.cctv.cn/article.html?toc_style_id=feeds_default&item_id=14020674124906140520&channelId=1119)｜发布：12月13日00:38）\n"
anchor = "- **特朗普与泽连斯基通话逾50分钟"
lines = s.split("\n")
out = []
inserted = False
for i, ln in enumerate(lines):
    out.append(ln)
    if (not inserted) and ln.startswith(anchor):
        # 插到该条之后（下一条之前）；此处 ln 是本条，后面通常跟空行
        pass
# 定位锚点后一个空行处插入
idx = None
for i, ln in enumerate(out):
    if ln.startswith(anchor):
        idx = i + 1
        break
if idx is not None:
    # 跳过紧随的空行，插在空行之后保持格式
    while idx < len(out) and out[idx].strip() == "":
        idx += 1
    out.insert(idx, item.rstrip("\n"))
    s = "\n".join(out)
    open(p, "w", encoding="utf-8").write(s)
    print("inserted at", idx)
else:
    print("ANCHOR NOT FOUND")
