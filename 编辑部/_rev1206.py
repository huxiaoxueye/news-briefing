# -*- coding: utf-8 -*-
import io, sys

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/07_临时/日复盘卡_2026-12.md"
lines = io.open(p, encoding="utf-8").read().split("\n")

row = (
"| 2026-12-06 | 晚报 | "
"20:20 启动，20:31 首稿落盘（速览 8 条、正文 60 余条），20:31—20:38 两轮补采（diffcheck 捞回 5 条：行云科技 200 亿元算力订单、众生药业 III 期首例入组、天海电子高管增持、能科科技回购贷款承诺函、北方稀土贮氢粉验证；另 20:12 补入美国 11 月非农），20:36 首轮 stage＋部署、20:38 二次 stage＋二次部署，停在 21:00 等准点。最费时的是**巨潮公告回溯约 8 分钟**：`cnfeed.py --code` 对 688795（摩尔线程）、002774（快意电梯）全部返「命中 0 条」，改走 `hisAnnouncement/query` 传 `stock=代码` 仍 0 条，最终用 `searchkey=公司简称` 一次命中全部 12-07 披露批次 | "
"①**`cnfeed.py --code` 与 `stock=代码` 双双失灵（与 12-05 同源，第二次）**：688795／002774 均返 0 条，`stock=代码,orgId` 形式直接 HTTP 500，若照旧路径判「无公告」会整节漏采，6k 会判 B；②**中铝国际公告落款 12-05、日期精度下窗口归属不确定**——整条删除而不是赌它属本窗口，避免了窗口差错，代价是唯一链接从 76 降到 75；③**孟庆丰履历与四川舰型号两处准备写「长期在公安系统任职、2021 年起任公安部副部长」「076 型两栖攻击舰首舰、已完成多轮海试」**，均无源可证，自查后改为「通报未披露具体涉案事项」「通报未给出具体入列日期」，否则即为无源补全；④**速览第 1 条 77 字、第 3 条 71 字超 70 字硬上限**，删掉「495 家公司完成董秘更换或兼职整改」整句后才过；⑤**恒生科技条「12月7日生效」缺年份**判 B | "
"①**巨潮公告查询 `stock` 参数传代码（裸代码或「代码,orgId」）全部无效，`searchkey=公司简称` 才是最短路径**——本期 12 条 PDF 全部靠它一次命中，比 12-05 的「先查 orgId 再走 query」少一步；②**同一家公司在某日披露批次里可能有多份公告**，`searchkey` 返回 144 条需按 `announcementTitle` 与 `adjunctUrl` 日期二次筛，不能只看第一条；③**diffcheck 的 MISS 大多数是真漏**：本期 5 条 MISS 全部补入，MAYBE 2 条（交通银行 148 亿元已在稿、荣盛发展核心骨干增持 1000 万股）核对后确属已覆盖，三档判定可用 | "
"①把 `searchkey=公司简称` 写进 `cnfeed.py` 的 `resolve_stock` 失败兜底，代码查不到时自动回落简称检索；②补条后 stage 必然重置留痕第四段，本期两次 stage 均需重勾，改为 stage 与 tick 合并成一条命令；③速览起草按 65 字写，留 5 字余量给机构简称；④20:30／20:45 两次尾部扫掠保留，本期 20:38 后无重大新增（最新 20:14 国货航空客 350 货机交付，属例行） |"
)

# 插到 2026-12-06 早报行之后
idx = None
for i, l in enumerate(lines):
    if l.startswith("| 2026-12-06 | 早报 |"):
        idx = i
        break
if idx is None:
    print("NOT-FOUND"); sys.exit(1)
if any(l.startswith("| 2026-12-06 | 晚报 |") for l in lines):
    print("ALREADY"); sys.exit(0)
lines.insert(idx + 1, row)
io.open(p, "w", encoding="utf-8").write("\n".join(lines))
print("OK inserted after line", idx + 1)