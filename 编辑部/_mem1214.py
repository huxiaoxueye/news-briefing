# -*- coding: utf-8 -*-
import os

auto = r'C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\.workbuddy\memory\automations\886f802c-e7a2-4ba9-a1e6-186b6df136b4\memory.md'
entry = """
## 2026-12-14 早报（周一，59 小时窗口 12-11 21:00—12-14 08:00）——**站点准点、微信未送达（ret -2）**
- 时序：07:20 开刊 → 07:27:16 首轮 stage → 等待期补 4 条后 07:29:10／07:30:57 再 stage＋部署 → 站上线并线上回归全过 → **08:00:09 finish：微信推送 `ret -2 prepare failed`，08:00:18 重试仍失败**，`--status`「推送失败 2 次，读者未收到」。
- 终稿：10/10 节、速览 8 条、正文 35 条、来源标注 35 处、链接 43（唯一 36）、9,609 字、**A0/B0**、36/36 唯一链接 200、内容确认 35/36（1 条巨潮 PDF 已 curl 验 application/pdf）。线上：200、46,568 字节、10 h2、43 href、占位符全 0、行首标点 0。
- **本期方法沉淀**：
  1. 周一 59 小时窗口的难点不是「收周末」，而是判断哪些已被 12-12 早报／12-13 早报／12-13 晚报覆盖。开稿第一步用 grep 抽三刊 200 余条标题（1 分钟），差集 46 条 MISS 逐条过筛后 0 条属 12-13 20:00 后新增。
  2. 汇编页差集当「数字校验器」而非「漏采清单」：晶华微的 1.52 亿元罚没、15 日起 *ST 晶华、罚款分项均只在汇编成段出现，专文（环球网／北京商报／21 世纪）另搜。
  3. 公告类条目起草即写全「处罚金额／生效日／简称变更」三要素，首版只写「停牌＋启动退市程序」属粗版，靠差集倒逼补。
  4. 等待期（07:29—07:31）补入 4 条硬增量：冀中能源立案（晚报重叠段重复采编）、稳市制度化、广东外贸 10.81 万亿元（④）、塞尔维亚 14 人（⑨）。
- 站点不变：https://daily-brief-82994.app.workbuddy.host/morning-2026-12-14.html?sharecode=73E3HRO2QN
- 复盘卡已补 12-14 早报两行，累计重算 25/37（主行）、25/43（全部行）、留痕 35/35。
"""
with open(auto, 'a', encoding='utf-8') as f:
    f.write(entry)
print('auto memory appended')

log = r'C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\.workbuddy\memory\2026-12-14.md'
os.makedirs(os.path.dirname(log), exist_ok=True)
day = """# 2026-12-14

## 新闻早报（周一，窗口 12-11 21:00—12-14 08:00）
- 成稿：`编辑部/05_归档/2026-12/新闻早报_2026-12-14.md`，35 条正文＋8 条速览，A0/B0，36/36 唯一链接 200。
- 站点：https://daily-brief-82994.app.workbuddy.host/morning-2026-12-14.html?sharecode=73E3HRO2QN （07:31 上线，200）。
- 微信：08:00:09、08:00:18 两次 `ret -2 prepare failed`，读者未收到；解法仍是用户用手机给 bot 发一条消息后重跑 `--finish`。
- 结论沉淀：周一先抽前两期早报＋前一日晚报的条目标题清单再扫掠；汇编页差集用来校验数字，不用来列漏采。
"""
if not os.path.exists(log):
    open(log, 'w', encoding='utf-8').write(day)
else:
    open(log, 'a', encoding='utf-8').write('\n## 新闻早报（08:00 档）\n- 成稿 35 条、A0/B0、站点 200；微信两次 ret -2 未送达，须用户激活会话后重推。\n')
print('daily log ok')
