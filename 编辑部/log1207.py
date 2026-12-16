# -*- coding: utf-8 -*-
import io

p = ".workbuddy/memory/2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

add = """
## 21:00 新闻晚报（自动化）

- 成稿 `编辑部/05_归档/2026-12/新闻晚报_2026-12-07.md`，59 条正文、15,742 字、来源 59 处、链接 67（唯一 54），A0/B0、54/54 全 200。
- 21:00:28 `--finish` 微信送达 HTTP 200，`--status` 返回 0，守时（迟 28 秒）；21:00:11 首跑被 `finish-BLOCKED-TRACE` 拦，补勾留痕后重跑成功。
- 文章页：https://daily-brief-82994.app.workbuddy.host/evening-2026-12-07.html?sharecode=73E3HRO2QN
- 关键结论：**晚报主防线是「19:32 公告速递后每 10 分钟扫 7×24 快讯」，diffcheck 只是补充防线**——本期 diffcheck 报 34 条 MISS 全为小额回购增持，一条未补；实补 11 条（汇舸环保、锦江集团、人保健康、东阳光、英伟达、电网办法、蓝色起源、伦铜、国晟、支付机构停新、*ST东珠）全部来自快讯轮扫。
- 定式：凡「近期／近日」开头的政策与人事条目，须同时写明公告日与报道日，主句锚定报道时点，否则机检判窗口外。
- 留痕单被 `--stage` 重置 5 次（53→55→57→58→59），收盘动作固定为「末轮 stage → 立即补勾 → 再 finish」。
"""

s = s.rstrip() + "\n" + add
io.open(p, "w", encoding="utf-8").write(s)
print("ok")