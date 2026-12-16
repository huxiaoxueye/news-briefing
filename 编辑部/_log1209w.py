# -*- coding: utf-8 -*-
"""把今日工作写入工作区日志（append-only）"""
import io, os
d = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/.workbuddy/memory"
os.makedirs(d, exist_ok=True)
P = os.path.join(d, "2026-12-09.md")
entry = """# 2026-12-09 工作日志

## 新闻晚报（21:00 刊）

- 成稿：`编辑部/05_归档/2026-12/新闻晚报_2026-12-09.md`，10/10 节、速览 8 条、正文 51 条、来源标注 51 处、链接 59（唯一 48）、13,606 字。
- 发布：21:00:07 `--finish` 一次成功（HTTP 200），迟 7 秒；`--status` 返回码 0，守时。四轮 stage（20:34:33／20:37:08／20:46:06／20:54:06）＋四次站点部署。
- 站点：https://daily-brief-82994.app.workbuddy.host/?sharecode=73E3HRO2QN （线上文章页 57,666 字节、目录页 51 期）
- 机检：A0/B0；48/48 唯一链接全 200、内容确认 46/48、假活链 0。
- 关键技术结论：
  1. 来源类 B 级（汇编页共用、转载未标原发、官方机构挂非官方域名）**优先换专文链接，不改正文措辞**，本期 6 项一轮清零。
  2. `emfeed.py` 的「政策速递」段要按时间戳逐条读完，只读前 8 条会漏 20:39 这种尾段公告（工行农行 2600 亿元定增）。
  3. 商务部服贸司两个页面须分清：`zcfg/zhzcfg/` 为通知原文、`zxdt/art/` 为负责人解读。
- 复盘卡：已填指标行与三问行，累计 16/27，留痕 28/28。
"""
if os.path.exists(P):
    s = io.open(P, encoding="utf-8").read()
    if "新闻晚报（21:00 刊）" in s:
        print("今日已记录，跳过")
    else:
        io.open(P, "a", encoding="utf-8").write("\n" + entry)
        print("已追加")
else:
    io.open(P, "w", encoding="utf-8").write(entry)
    print("已创建")