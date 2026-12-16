# -*- coding: utf-8 -*-
import io

p = "07_临时/日复盘卡_2026-12.md"
s = io.open(p, encoding="utf-8").read()

# 指标表：在 12-10 午报行之后追一晚报行
anchor = "| 2026-12-10 午报 |"
i = s.find(anchor)
assert i > 0
j = s.find("\n", i)
line = s[i:j]

row = (
    "\n| 2026-12-10 晚报 | **0/1（21:00:13、21:00:19 两次 finish 均报 `ret -2 prepare failed`，微信未送达；"
    "`--status` 返回码 8。成稿与站点按时交付：三轮 stage（20:34:10／20:37:00／20:42:34）＋三次部署，"
    "线上文章页 200 / 61,255 字节、目录页 200。两次重试即停手，未做无谓空跑）** | 1/1 | "
    "0／0（机检 A0/B0；52/52 唯一链接全 200、内容确认 47/52，5 条巨潮 PDF 已逐份验 application/pdf 并读正文；"
    "正文 53 条、速览 8 条、来源标注 53 处、链接 62（唯一 52）、14,646 字） |"
)
s = s[:j] + row + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
print("指标行已加")