#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编辑部推送总入口  publish.py  v2.15
===================================
一条命令完成：成稿 → 公众号文章页 → 更新目录 → 发布上线 → 推送微信（纯文本）。

v2.4 新增「留痕人工确认拦截」（2026-11-28 第二次自检整改措施 20）
------------------------------------------------------------------
问题：13 份留痕单只有 1 份真被人工勾过（8%）。`trace.py` 把必采九类与科技
      三线的命中情况做成表，人只需通读判定、在第四段勾选。但机器生成的那
      一半做了、人确认的那一半全空——"人做最后一成判断"这句写在留痕单里，
      就成了没人做的那一成。

解法：`--finish` 前置留痕检查。三个判定行须逐行勾 ☑，且勾了必须填说明
      （"说明：______" 留空即视为没判），未通过拒绝推送、返回码 4。

      与措施 19 同思路：让流程走不完就发不出去，而不是提醒"记得做"。
      拦截写入 publish_timing.log，标记 finish-BLOCKED-TRACE。

      `--force-early` 只管早发、**不跳过留痕**（留痕是质量项，不是时间项）。
      确无留痕单的补发场景用 `--force-trace` 显式跳过并留痕。

v2.2 新增「早发硬拦截」（2026-11-28 自检整改措施 19）
------------------------------------------------------------------
问题：9 期里早发 4 次，最严重 11-26 晚报早发 30 分钟，导致 19:00《新闻联播》
      档与盘后公告全部漏在刊外，28 分钟内补 29 条才救回。章程 2.1 写明
      "不早发"，但靠人自觉反复失守——写完了就想发，而写完通常早于准点。

解法：`--finish` 前置时钟校验。早于准点 30 秒以上即拒绝推送、返回码 3，
      只允许跑 `--stage`。应急补发用 `--force-early` 显式跳过并留痕。

      拦截会写入 publish_timing.log，标记为 finish-BLOCKED。

v2.0 新增「发布窗口快速通道」（总编辑 2026-11-24 要求：指定时间后 10 分钟内完成发布）
------------------------------------------------------------------
问题：发布站点只能由对话内的工具调用完成，没有命令行入口。原流程把
      渲染 → 部署 → 验活 → 推送 串成一条长链，中途必须插入一次工具调用，
      旧脚本的验活步骤排在部署之前，必然误判死链。且每次往返都有固定开销。

解法：把一条链拆成**部署前**与**部署后**两段，中间只留一次工具调用。

    # ① 部署前（T+0，约 2 秒）：自检 + 渲染 + 推导链接，不验活不推送
    python publish.py <成稿.md> --stage

    # ② 部署（唯一需要工具调用的一步，约 30—60 秒）
    #    用 sites 发布能力发布 06_文章页

    # ③ 部署后（T+2，约 16 秒）：验活 + 推送微信
    python publish.py <成稿.md> --finish

全程约 1 分钟，10 分钟窗口留足重试余量。每次执行都写 07_临时/publish_timing.log，
可事后核验是否守时。

用法：
    python publish.py <成稿.md>              # 旧版全流程（自检后直接验活+推送，需已部署）
    python publish.py <成稿.md> --stage      # 【快速通道①】自检+渲染+推导链接
    python publish.py <成稿.md> --finish     # 【快速通道②】验活+推送
    python publish.py <成稿.md> --dry-run    # 演算，不部署不推送
    python publish.py <成稿.md> --check      # 只检查，不发布不推送

退出码：0 成功；1 失败；2 参数错误；3 早发被拦；4 留痕未确认被拦
"""
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.join(HERE, "06_文章页")
TIMING_LOG = os.path.join(HERE, "07_临时", "publish_timing.log")

BASE = "https://daily-brief-82994.app.workbuddy.host"
SHARE = "73E3HRO2QN"

VERSION = "v2.15"


def check_trace(src):
    """留痕单人工确认检查（v2.4，自检整改措施 20）。

    返回 None 表示已确认（可以推）；返回字符串表示拦截理由。

    背景：留痕单是防"漏采、误判"的最后一道人工关。`trace.py` 把必采九类与
    科技三线的命中情况做成表，人只需通读判定、在第四段勾选。但 13 份留痕单
    里只有 1 份真被勾过（8%）——机器生成的那一半做了，人确认的那一半全空。
    "人做最后一成判断"这句写在留痕单里，就成了没人做的那一成。

    判定口径（必须按行看，不能只看符号总数）：
      · 三个判定行，每行至少一个 ☑ 才算该行已确认
      · "说明：______" 是未填占位符——本行该说明事项却没写，视为未完成
        （例：11-28 午报三行都勾了，但"有（说明：______）"的说明栏空着，
         这种"勾了但没填"不应放行）
      · 三个判定行全部通过才算整单已确认

    行定位方式：按"| 必采九类…|"等三个已知行首逐行取，行数不足即判缺失。
    """
    base = os.path.basename(src)
    # 文件名是「刊名_日期」，如 新闻午报_2026-11-28.md。
    # 留痕单是「留痕_日期_刊名」，如 留痕_2026-11-28_新闻午报.md —— 顺序相反，
    # 别把两者搞混（v2.4 初版就在这里写反过，导致全部放行）。
    m = re.search(r"(新闻[早午晚]报)_(\d{4}-\d{2}-\d{2})", base)
    if not m:
        return None  # 认不出刊期，不拦
    kind, day = m.group(1), m.group(2)
    trace = os.path.join(HERE, "07_临时", f"留痕_{day}_{kind}.md")

    if not os.path.isfile(trace):
        return f"留痕单不存在：07_临时/留痕_{day}_{kind}.md（需先跑 trace.py 生成）"

    try:
        text = open(trace, encoding="utf-8").read()
    except Exception as e:
        return f"留痕单无法读取：{e}"

    blk = re.search(r"##\s*四、人工确认(.*?)(?=\n##\s|\Z)", text, flags=re.S)
    if not blk:
        return "留痕单缺「四、人工确认」整段——格式被改坏，请重新生成"
    seg = blk.group(1)

    rows = {
        "必采九类判定是否有误判": "九类误判",
        "科技三线归线是否正确": "三线归线",
        # 2026-11-30（措施 30）：原来第三行是「是否有漏采」，一句自评即可勾"无"，
        # 11-30 晚报正是在这一行勾了"无"、实际漏采 9 条。改为必填两数并核对相等。
        "4.1 清单是否逐条核过": "必采清单逐条核对",
    }
    missing, unfilled, unchecked = [], [], []
    for key, label in rows.items():
        # 取该行（到行末）
        lm = re.search(r"^\s*\|[^|\n]*" + re.escape(key) + r"[^|\n]*\|(.*)$",
                       seg, flags=re.M)
        if not lm:
            missing.append(label)
            continue
        line = lm.group(1)
        # 只取被勾选的那一项，检查其内部是否还留着空占位符。
        # 关键：`☑ 无　☐ 有（说明：______）` 是**已勾完且无需填说明**的正常形态，
        # 不能因为整行里有 ______ 就判未填——那会误伤所有勾"无"的稿子。
        marks = re.findall(r"☑([^☐|]*)", line)
        if not marks:
            unchecked.append(label)
            continue
        if any("______" in s for s in marks):
            unfilled.append(label)

    if missing:
        return f"留痕单「四、人工确认」缺判定行：{'、'.join(missing)}（格式被改坏，请重新生成）"
    if unchecked:
        return (f"留痕单未人工确认：{'、'.join(unchecked)} 未勾选"
                f"（文件 07_临时/留痕_{day}_{kind}.md 第四段）")
    if unfilled:
        return (f"留痕单勾选但未填说明：{'、'.join(unfilled)} 的「说明：______」仍为空"
                f"——勾了必须写清理由，否则等于没判")

    # 措施 30（2026-11-30）：4.1「必采清单 n 条／见报 n 条」两个数字必须真填且相等。
    # 为什么单列一段而不是并进 rows：它不是"勾一下"，是"填两个数"，判法不同。
    # 11-30 晚报在同一份留痕单里九类全 ✅、漏采 9 条（含金正恩访华、杜特尔特受审），
    # 根因就是只统计了词表触发次数、没有逐条核对清单在不在稿里。
    n1 = re.search(r"本窗口必采清单共\s*n?\s*条\s*\|\s*_*\s*(\d+)\s*条", seg)
    n1b = re.search(r"本窗口必采清单共\s*n\s*条\s*\|\s*(\d+)\s*条", seg)
    n2 = re.search(r"稿中已见报\s*n?\s*条\s*\|\s*_*\s*(\d+)\s*条", seg)
    n2b = re.search(r"稿中已见报\s*n\s*条\s*\|\s*(\d+)\s*条", seg)
    a = next((x.group(1) for x in (n1, n1b) if x), None)
    b = next((x.group(1) for x in (n2, n2b) if x), None)
    if a is None or b is None:
        return ("留痕单 4.1「必采清单逐条见报核对」两个数字未填"
                "（须写「共 N 条」「已见报 N 条」，不能留 ____；"
                "这一步不能由「命中 9/9 类」代替）")
    if a != b:
        return (f"留痕单 4.1 清单 {a} 条、见报 {b} 条，不相等即漏采 "
                f"—{int(a) - int(b)} 条。须先补稿或逐条写明不采理由，再签发")
    return None


def check_duplicate(src):
    """重复推送检查（v2.14，2026-12-04 措施 34）。

    返回 None 表示未发过（可以推）；返回字符串表示拦截理由。

    背景：12-04 早报 08:48:33 与 08:48:39 **相隔 6 秒各 finish 一次**，
    读者实打实收到两条。6 秒不可能是有意补发，只可能是手滑或重复执行。
    这不是孤例——全量统计 11 天 27 个刊次，有 7 个刊次出现多次 finish：
      12-01 早报 3 次、12-04 早报 3 次、12-02 晚报 2 次、12-03 早报 2 次…
    即约四分之一的刊次读者收到重复消息。

    为什么以前没发现：台账把"又发了一次"记成两行 finish，看上去只是
    "这天很努力"，没人会去数同一刊有几行。数据底座如实记了，
    却没人读它——与措施 33 同源：**记了不等于有人看**。

    为什么不能靠人：早发有拦截、留痕有拦截、验活有拦截，唯独"发过了"
    没有。前面几道闸都建立在"人会不小心重复"这个假设上，
    却偏偏漏掉了最直接的一种。

    判据：同一刊名 + 同一日期，台账里已有成功的 finish 行即视为已发。
    刻意重发（补编后重推、换链接重推）用 --force-duplicate 显式放行，
    并在台账留 finish-DUP 行，让"故意的重复"与"手滑的重复"可区分。
    """
    import glob
    base = os.path.basename(src)
    m = re.search(r"(新闻[早午晚]报)_(\d{4}-\d{2}-\d{2})", base)
    if not m:
        return None                      # 刊名不合规，无从判断，不拦
    day = m.group(2)
    hits = []
    if os.path.isfile(TIMING_LOG):
        for ln in open(TIMING_LOG, encoding="utf-8"):
            p = ln.rstrip("\n").split("\t")
            if (len(p) >= 3 and day in p[0]
                    and os.path.basename(p[1]) == base
                    and p[2] in ("finish", "finish-FULLFLOW", "finish-DIRECT")):
                hits.append(p[0][11:])
    if not hits:
        return None
    return (f"本刊当日已成功推送 {len(hits)} 次（{'、'.join(hits)}）。"
            f"再推一次，读者会收到重复消息。"
            f"若确为补编后重推，加 --force-duplicate 并在回复中说明理由。")


def check_early(src):
    """早发检查（v2.2，自检整改措施 19）。

    返回 None 表示未早发（可以推）；返回字符串表示拦截理由。

    准点：早报 08:00 / 午报 12:30 / 晚报 21:00。
    容差 30 秒——机器抖动不该被拦，但"提前几分钟发"必须拦。

    设计说明：为什么不用"到了才允许发"的宽松判断？
    因为历史失守都是"写完了就发"，而写完通常早于准点 10—30 分钟。
    把容差放宽到分钟级，等于放行全部历史错误场景。
    """
    base = os.path.basename(src)
    targets = (("早报", "08:00"), ("午报", "12:30"), ("晚报", "21:00"))
    target = None
    for kw, hm in targets:
        if kw in base:
            target = hm
            break
    if not target:
        return None  # 认不出刊期，不拦

    now = datetime.now()
    th, tm = (int(x) for x in target.split(":"))
    due = now.replace(hour=th, minute=tm, second=0, microsecond=0)
    delta = (now - due).total_seconds()

    if delta < -30:
        mins = abs(delta) / 60
        return f"当前 {now:%H:%M:%S}，{base[:4]}准点为 {target}，早发 {mins:.0f} 分钟"
    return None


def status_report(src):
    """「今天这一刊到底发出去了没有」——只读台账，不做推断。

    为什么单列一个查询模式（2026-12-01 事故）：
        当晚 20:45 末轮 --stage 完成后，站点 200、页面关键词命中、机检全绿，
        于是被判为"发布完成"。实际 21:37 才跑 --finish，迟 37 分 32 秒。
        这是**静默漏发**：成稿在、页面在、验证全过，唯独读者一条没收到。
        没有任何一步在问"finish 跑了吗"，因为 stage 的成功信号足够响亮，
        掩盖了 finish 根本没被执行这个事实。

        人能记住的检查项最多三条，而流程有十几步。凡是"要靠人记得查"的，
        早晚会漏。故把它做成一条命令：跑完发布后顺手敲一次，
        台账里有没有 finish 行、几点的，一眼看到，不必回忆。

    返回码：0 已发布 finish；6 只有 stage、疑似漏发；7 当日无任何记录。
    """
    import glob
    base = os.path.basename(src)
    m = re.search(r"(新闻[早午晚]报)_(\d{4}-\d{2}-\d{2})", base)
    kind = m.group(1) if m else "刊次未知"
    day = m.group(2) if m else datetime.now().strftime("%Y-%m-%d")
    # 【准点口径修正 v2.13】2026-12-02 发现。原写法：
    #   due = {"早报": "08:00", ...}.get(kind, "21:00")
    # 但正则 group(1) 捕获的是「新闻早报」（含"新闻"二字），键对不上，
    # 一律落到默认 21:00 —— 于是早报 08:24 发布被显示成「准点 21:00」，
    # 且迟到判定 no-op（"08:24:01" > "21:00:00" 恒为假），早报午报永远算"没迟到"。
    # 这类 bug 不报错、不拦截，只是把一个"迟了"安静地显示成"正常"，
    # 比崩溃更危险。故改为按刊别后缀取准点，取不到才算未知。
    due = {"早报": "08:00", "午报": "12:30", "晚报": "21:00"}.get(
        kind.replace("新闻", ""), "21:00")

    rows = []
    if os.path.isfile(TIMING_LOG):
        for ln in open(TIMING_LOG, encoding="utf-8"):
            p = ln.rstrip("\n").split("\t")
            if len(p) >= 3 and day in p[0] and os.path.basename(p[1]) == base:
                rows.append(p)

    print(f"发布状态核查　{kind}　{day}　准点 {due}")
    print("=" * 64)
    if not rows:
        print("  台账无任何记录：既未 stage，也未 finish。")
        print("  → 稿子可能还没进发布流程。")
        return 7

    for p in rows:
        print(f"  {p[0][11:]}  {p[2]:<22s} {p[3] if len(p) > 3 else ''}")

    fin = [p for p in rows if p[2] == "finish"]
    flow = [p for p in rows if p[2] == "finish-FULLFLOW"]
    # finish-DUP 是"人为确认的重推"，它确实送到了读者手上，故计入已发布；
    # 但必须单列计数——否则同一条消息发了两遍，台账上只显示"共 1 次"。
    dup = [p for p in rows if p[2] == "finish-DUP"]
    dry = [p for p in rows if p[2] == "finish-DRY"]
    blocked = [p for p in rows if p[2].startswith("finish-BLOCKED")]
    failed = [p for p in rows if p[2] == "finish-FAILED"]
    stg = [p for p in rows if p[2] == "stage"]

    print("-" * 64)
    if fin or flow or dup:
        sent = fin + flow + dup
        sent.sort(key=lambda p: p[0])
        last = sent[-1]
        t = last[0][11:]
        print(f"  ✅ 已发布：{last[2]} {t}（共 {len(sent)} 次）")
        if len(sent) > 1:
            # 措施 34：读者收到几条必须说清楚。"共 N 次"如果只数 finish，
            # 一次人为重推会被抹掉；而重复恰恰是最该被看见的事。
            print(f"  ⚠ 读者收到 {len(sent)} 条：{'、'.join(x[0][11:] for x in sent)}")
            if dup:
                print(f"    其中 {len(dup)} 次为 --force-duplicate 显式重推（台账已留 finish-DUP）")
        if failed:
            # 失败在前、成功在后，是最常见的"重推成功"形态——不算异常，但要说出来，
            # 否则事后看台账会以为一次就过，掩盖了通道不稳定的真实频率。
            print(f"  ⓘ 此前失败 {len(failed)} 次（{failed[-1][0][11:]}），本次为重推成功")
        if t > f"{due}:00" or (t[:5] == due and t[6:8] != "00"):
            h, mi, se = (int(x) for x in t.split(":"))
            dh, dm = (int(x) for x in due.split(":"))
            late = (h * 60 + mi + se / 60) - (dh * 60 + dm)
            if late > 0:
                print(f"  ⚠ 迟 {int(late)} 分 {round((late - int(late)) * 60)} 秒（准点 {due}）")
        return 0
    if dry:
        print(f"  ⓘ 仅有 finish-DRY（{dry[-1][0][11:]}）：那是演练，不计发布。")
    if blocked:
        print(f"  ✗ finish 被拦截：{blocked[-1][2]}　{blocked[-1][4] if len(blocked[-1]) > 4 else ''}")
    if failed:
        # v2.12：失败与"没跑"必须分开说。两者处置相反——
        # 失败是通道问题（再推一次即可），没跑是流程问题（得去补 stage→finish 全链）。
        print(f"  ✗ 推送失败 {len(failed)} 次，最近一次 {failed[-1][0][11:]}：读者未收到。")
        print("  → 处置：确认微信通道（手机给 bot 发一条消息激活会话），再跑 --finish 重推。")
        return 8
    print(f"  ✗ 未发布：{len(stg)} 次 stage，但台账无 finish 行。")
    print("  → stage ≠ 发布。stage 只把页面渲染好，读者收不到任何东西。")
    print(f"  → 处置：python publish.py \"{src}\" --finish")
    return 6


def stamp(msg):
    """带秒级时间戳输出，便于核验守时。"""
    t = datetime.now().strftime("%H:%M:%S")
    print(f"  [{t}] {msg}")


def log_timing(record):
    """追加一行到计时台账，用于事后核验 10 分钟硬线。"""
    try:
        os.makedirs(os.path.dirname(TIMING_LOG), exist_ok=True)
        # 【行尾统一 v2.13】2026-12-02 发现。台账里 33 行是 \r\n、115 行是 \n，
        # 因为文本模式写入在 Windows 上把 \n 转成了 \r\n，而早期手工/工具写入是裸 \n。
        # 混合行尾平时无害（解析按 \t 切、rstrip("\n")），但只要有一处做末字段精确匹配，
        # 那 33 个尾随 \r 就会让匹配静默失败——又是一个"不报错但答案错"的坑。
        # 故显式指定 newline="\n"，此后新记录一律裸 \n，与多数行一致。
        with open(TIMING_LOG, "a", encoding="utf-8", newline="\n") as f:
            f.write(record.replace("\r", "") + "\n")
    except Exception:
        pass


def verify_url(url, tries=3, wait=6):
    """推送前必须验活：链接 200 才推，否则读者点开是 403/404 死链。

    发布是异步的，刚 deploy 完可能还没生效，所以给几次重试。
    """
    code = "?"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, method="GET")
            req.add_header("User-Agent", "Mozilla/5.0 (edition-qc)")
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status == 200:
                    return True, 200
        except urllib.error.HTTPError as e:
            code = e.code
        except Exception as e:
            code = str(e)[:60]
        if i < tries - 1:
            print(f"    链接暂不可用（{code}），{wait}s 后重试第 {i+2} 次…")
            time.sleep(wait)
    return False, code


def run(cmd, quiet=False, **kw):
    """执行子进程。quiet=True 时只报结果不刷全文（用于留痕等长输出脚本）。"""
    print(f"  $ {' '.join(cmd[1:])}")
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", **kw)
    if p.stdout.strip() and not quiet:
        for line in p.stdout.strip().split("\n"):
            print("    " + line)
    elif quiet and p.returncode == 0:
        # 只摘出关键行，避免留痕单全文淹没发布日志
        for line in p.stdout.strip().split("\n"):
            if line.startswith("[已写入]"):
                print("    " + line)
    if p.returncode != 0 and p.stderr.strip():
        for line in p.stderr.strip().split("\n")[:6]:
            print("    ! " + line)
    return p.returncode


def derive_url(src):
    """由成稿文件名推导文章页 URL（不依赖人工拼接，避免日期写错）。"""
    base = os.path.splitext(os.path.basename(src))[0]
    slug = "brief"
    if "早报" in base:
        slug = "morning"
    elif "午报" in base:
        slug = "noon"
    elif "晚报" in base:
        slug = "evening"
    d = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", base)
    if d:
        fname = f"{slug}-{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}.html"
    else:
        dm = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日", base)
        fname = (f"{slug}-{dm.group(1)}-{int(dm.group(2)):02d}-{int(dm.group(3)):02d}.html"
                 if dm else f"{slug}.html")
    return f"{BASE}/{fname}?sharecode={SHARE}", os.path.join(SITE_DIR, fname)


def do_render(src, py):
    """渲染文章页 + 更新目录。返回 (ok, url, local)。"""
    print("\n[渲染] 生成公众号文章页")
    rc = run([py, os.path.join(HERE, "render_article.py"), src,
              "--dir", SITE_DIR, "--index"])
    if rc != 0:
        print("  ！渲染失败")
        return False, None, None
    url, local = derive_url(src)
    if not os.path.isfile(local):
        print(f"  ！预期文章页不存在：{local}")
        return False, url, local
    print(f"  链接：{url}")
    return True, url, local


def do_push(src, url, py, dry):
    print("\n[推送] 微信（纯文本 + 裸网址）")
    cmd = [py, os.path.join(HERE, "push_card.py"), src, "--url", url]
    # 【去重记账 v2.13】2026-12-02 措施 33。
    # push_card.py v3.1 起，自己直调时也会往台账写一行 finish-DIRECT/finish-FAILED。
    # 但本脚本 do_push() 的成败由调用方统一记（成功记 finish、失败记 finish-FAILED），
    # 若放它自己记，一次推送就在台账上留两行，一天下来对不上数。
    # 故传 --no-log：记账权归本脚本，本脚本不给它重复的机会。
    if not dry:
        cmd.append("--no-log")
    if dry:
        cmd.append("--dry-run")
    rc = run(cmd)
    if rc != 0:
        print("  ！推送失败（成稿已落盘，交付不受影响，须如实报告）")
        return False
    return True


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    dry = "--dry-run" in args
    check = "--check" in args
    no_selfcheck = "--skip-selfcheck" in args
    stage = "--stage" in args
    finish = "--finish" in args
    status = "--status" in args

    # 【未知参数不得静默走全流程 v2.11】2026-12-01 事故。
    # 背景：当晚想用 `--status` 查台账，但该分支未接入 main()。脚本不报错，
    # 直接落到末尾的「原全流程（保留兼容）」分支——**完成了一次真实推送**。
    # 这是把"写错的参数"翻译成"对外发了一条消息"：没有任何环节会拦，
    # 因为全流程本来就是合法路径，它只是不该被一个错拼的参数触发。
    # 与 11-30「--finish --dry-run 污染台账」同源：工具不区分意图与实做。
    # 故收紧：带 - 开头的参数必须在白名单内，否则拒绝执行、一行不发。
    KNOWN = {"--stage", "--finish", "--status", "--dry-run", "--check",
             "--skip-selfcheck", "--force-early", "--force-trace",
             "--force-sync", "--force-duplicate", "--url", "--acquire", "--sync"}
    unknown = [a for a in args if a.startswith("-") and a.split("=")[0] not in KNOWN]
    if unknown:
        print(f"  ✗ 未知参数：{'、'.join(unknown)}")
        print("    为避免误触发全流程推送，本次未执行任何动作。")
        print("    可用：--stage / --finish / --status / --dry-run 等，见文件头说明。")
        return 2

    src = None
    for a in args:
        if not a.startswith("-") and os.path.isfile(a):
            src = a
            break
    if not src:
        print("需要存在的成稿路径")
        return 2
    if stage and finish:
        print("--stage 与 --finish 不能同时使用")
        return 2
    if status:
        return status_report(src)

    py = sys.executable
    t_start = time.time()
    print(f"publish.py {VERSION}　模式：" +
          ("快速通道①部署前" if stage else "快速通道②部署后" if finish else "全流程"))
    print(f"  成稿：{src}")
    stamp("开始")

    # ========== 快速通道①：部署前（自检 + 渲染 + 推导链接） ==========
    if stage:
        if no_selfcheck:
            print("\n[1/3] 成稿自检（跳过）")
        else:
            print("\n[1/3] 成稿自检")
            # 措施 18（v2.3，2026-11-28）：文末「N条唯一链接」禁手填，先脚本回写再校验。
            # 该项已连错 5 次，靠人记住最终链接数是不可能的——条目边写边删。
            rc = run([py, os.path.join(HERE, "selfcheck.py"), src, "--fix-links"])
            if rc != 0:
                print("  ！自检未通过（存在 A 级问题），按纪律不得发布。")
                return 1
        # 留痕自动生成（v2.1）：把「必采九类／科技三线」留痕从手填改为自动产出。
        # 耗时约 0.1s，不影响时效；失败不阻断发布（留痕缺失不构成 A 级事故）。
        print("\n[2/3] 留痕单生成（必采九类＋科技三线）")
        rc_t = run([py, os.path.join(HERE, "trace.py"), src, "--write"],
                   quiet=True)
        if rc_t != 0:
            print("  ⚠ 留痕单生成失败，不影响发布；请人工补录")

        # 【压缩规划 v2.15】2026-12-04（措施 41）。
        # selfcheck 已经会报"超 200 字"，但只说超了、不说要砍多少。
        # 12-04 早报的教训正是这个：首轮 31 条超限、4000 余字要减，
        # 因为不知道总量，逐句试探每轮只删 10—15 字，**跑了 7 轮、耗 40 分钟，
        # 超过采编与核查之和**。
        # 复盘卡当时就写下了对策——「一次性按目标 = 上限 × 0.95 反推要砍多少字」，
        # 但对策留在文档里没变成工具，于是下一期照旧。
        # 这里把它接进 stage：每轮渲染前先给出总量与每条配额，
        # 让"砍多少"在第一轮就清楚，而不是试探到第七轮。
        # 不阻断（selfcheck 的 A/B 级判定才是闸门），只提供行动指引。
        # 注意这里必须 quiet=False：--plan 有超限时返回码为 1，
        # 而 run(quiet=True) 只在返回码为 0 时才摘关键行——**超限时输出会被整个丢掉**。
        # 头一版就是用了 quiet=True，结果只打印了一句"上方是压缩规划"，
        # 而规划本身根本没显示：等于告诉人"去砍"却不给砍多少，正是要修的那个毛病。
        rc_p = run([py, os.path.join(HERE, "draftcheck.py"), src, "--plan"],
                   quiet=False)
        if rc_p == 1:
            print("  ⓘ 上方是压缩规划：按「需砍字数」从大到小处理，一轮到位。")
            print("    逐句试探是 12-04 早报迟 42 分钟的直接原因。")

        ok, url, _ = do_render(src, py)
        if not ok:
            return 1
        el = time.time() - t_start
        stamp(f"部署前完成，用时 {el:.1f}s —— 下一步：发布站点，再跑 --finish")
        log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\tstage\t{el:.1f}s\t{url}")
        # 【stage 必须自报"还没发" v2.13】2026-12-02 事故（措施 33）。
        # 同一句提醒，12-01 晚报漏发一次、12-02 午报又漏一次，两次都是
        # 「stage 成功后以为完事」。原因是 stage 的成功信号太响亮：
        # 页面 200、机检全绿、链接可用——而"finish 没跑"是完全静默的。
        # 人对着满屏绿色，很难想起还差一步。
        # 故让工具在退场时自己喊一句，把"静默的缺失"变成"响亮的待办"。
        # 这不是提示语，是流程边界：本命令只做到这里，下面两步没做。
        print()
        print("  ⚠ 本命令到此为止：页面已渲染，但【读者还没收到】。")
        print("    还差两步，缺一步即等于没发布：")
        print("      ② 发布站点（sites 发布 06_文章页）")
        print(f"      ③ python publish.py \"{src}\" --finish")
        print("    收工前必须核验，非 0 即为未完成：")
        print(f"      python publish.py \"{src}\" --status")
        return 0

    # ========== 快速通道②：部署后（验活 + 推送） ==========
    if finish:
        # 【留痕硬拦截 v2.4】2026-11-28 自检整改措施 20。
        # 背景：13 份留痕单只有 1 份真被人工勾过（8%）。机器生成的那一半做了，
        # 人确认的那一半全空——"人做最后一成判断"这句写在留痕单里，就成了
        # 没人做的那一成。与措施 19 同思路：让流程走不完就发不出去。
        # 注意：--force-early 只管早发，不跳过留痕（留痕是质量项，不是时间项）；
        # 确无留痕单的补发场景用 --force-trace 显式跳过并在日志留痕。
        if "--force-trace" not in args:
            tr = check_trace(src)
            if tr:
                print(f"\n  ✗ 留痕拦截：{tr}")
                print("    留痕单是防「漏采、误判」的最后一道人工关。")
                print("    处置：打开该文件第四段，逐行勾选 ☑ 并填写说明理由；")
                print("          三个判定行全部确认后，再跑 --finish。")
                print("    确无留痕单可确认（历史补发等），加 --force-trace 并在回复中说明理由。")
                log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\tfinish-BLOCKED-TRACE\t0s\t{tr}")
                print(f"    （现在仍可跑 --stage 渲染与核查，不受影响）")
                return 4

        # 【早发硬拦截 v2.2】2026-11-28 自检整改措施 19。
        # 背景：9 期里早发 4 次（最严重 11-26 晚报早 30 分钟，致《新闻联播》档与盘后公告
        # 全部漏采，28 分钟补 29 条才救回）。章程写了"不早发"，靠人自觉反复失守，
        # 故改为代码拦截：早于准点即拒绝推送，只允许跑 --stage。
        # 可用 --force-early 显式跳过（应急补发用，会在日志留痕）。
        if "--force-early" not in args:
            early = check_early(src)
            if early:
                print(f"\n  ✗ 早发拦截：{early}")
                print("    章程 2.1「不早发」——准点是承诺，早发会截断窗口，")
                print("    早发时点之后的新闻将全部漏在刊外。")
                print("    现在只能跑 --stage（渲染、核查），到点再跑 --finish。")
                print("    确需应急补发，加 --force-early 并说明理由。")
                log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\tfinish-BLOCKED\t0s\t{early}")
                return 3
        # 【重复推送硬拦截 v2.14】2026-12-04 措施 34。
        # 12-04 早报 6 秒内 finish 两次，读者收到两条；全量 27 个刊次里 7 个重复。
        # 放在早发检查之后：先判"到点没有"，再判"发过没有"——
        # 顺序反了会让人以为是被时钟拦的，实际是重复，排查方向就错了。
        if "--force-duplicate" not in args:
            dup = check_duplicate(src)
            if dup:
                print(f"\n  ✗ 重复推送拦截：{dup}")
                print("    读者收到两条，比晚发更糟——晚发只是迟，重复是打扰。")
                print("    处置：①确认上一次是否真的送达（看台账 finish 行的时间）；")
                print("          ②确需重推（补编后内容变了）加 --force-duplicate，并说明理由。")
                log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\t"
                           f"finish-BLOCKED-DUP\t0s\t{dup[:120]}")
                return 9
        # 放行时**不额外记 finish-DUP**：成功分支末尾本来就会记一行 finish，
        # 再记一行等于一次推送占两行，--status 会把同一次算成两次（实测显示
        # "共 5 次"、同一时刻出现两遍）。"人为确认"这个信息写在 finish 行的
        # 备注里即可，一行一次，账才对得上。

        url, local = derive_url(src)
        if not os.path.isfile(local):
            print(f"  ！文章页不存在：{local}，请先跑 --stage")
            return 1

        # 【成稿↔页面对账 v2.8】2026-11-30 自检整改措施 28。
        # 背景：11-30 晚报 21:00 准点 finish、站点上线、74 条唯一链接全 200、
        # 门禁留痕机检验活五道关全绿——但页面上只有 60 条，成稿 72 条。
        # 21:00 后又补采 12 条，稿改了站没重跑。**没有任何一项在问
        # "页面还是不是这份稿"**：验活验的是稿里的链接，不是稿有没有上线。
        # 这道闸放在 finish 入口：页面与成稿条目数不等就拒绝推送，
        # 让"发出了一份旧稿"从"事后 22 分钟才发现"变成"当场发不出去"。
        if "--force-sync" not in args:
            sy = run([py, os.path.join(HERE, "selfcheck.py"), "--sync"])
            if sy != 0:
                print(f"\n  ✗ 同步拦截：文章页与成稿条目数不一致（见上）")
                print("    推送的是页面上那一版，不是刚改好的这一版。")
                print("    处置：重跑 publish.py --stage 使页面与成稿一致，再 --finish。")
                print("    确属页面条目数口径差异（如速览并入正文），加 --force-sync 并在回复中说明。")
                log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\tfinish-BLOCKED-SYNC\t0s\t页面与成稿条目数不一致")
                return 5
        print(f"\n[1/2] 链接验活\n  {url}")
        if dry:
            print("  —— DRY RUN，跳过 ——")
        else:
            ok, code = verify_url(url)
            if not ok:
                print(f"  ！链接不可用（{code}），放弃推送，避免发出死链。")
                print("    常见原因：站点尚未发布完（重新发布后重试 --finish 即可）。")
                return 1
            print("  200 OK")
        if not do_push(src, url, py, dry):
            # 【推送失败也必须记账 v2.12】2026-12-02 事故（措施 33）。
            # 背景：12-02 早报 08:12 --finish 报微信 ret -2 prepare failed，
            # 08:24 重推成功。但台账里只有一条 08:24 的 finish，
            # **08:12 那次失败完全不存在**——事后谁也看不出当天推过两次。
            # 12-02 午报更极端：12:03 stage 成功后 finish 从未执行，
            # 读者一条没收到，而台账只有一行 stage，看起来"流程走完了"。
            # 共同点：`return 1` 直接跳出，没留任何痕迹。工具把"失败"和"没发生"
            # 记成了同一件事，而这两件事的处置完全相反（失败→重推；没发生→去补跑）。
            # 故：任何一次真的尝试过推送，都必须在台账上有一行，标明成败。
            log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\t"
                       f"finish-FAILED\t0s\t推送未成功（读者未收到），status 须为失败而非无记录")
            return 1
        el = time.time() - t_start
        stamp(f"发布完成，本步用时 {el:.1f}s")
        # 【dry-run 不得记 finish v2.10】2026-11-30 自检整改措施 31。
        # 背景：验证 --sync 门禁时在真实晚报上跑 --finish --dry-run，日志留下
        # 21:35:34／39／54 三笔与真实发布无法区分的 finish 记录，daybrief 据此
        # 判"晚 35 分钟"——**验证动作本身污染了数据底座，还生成了一个不存在的事实**。
        # 与措施 25（回写工具把对的数改错）同源：工具不区分"演算"与"实做"，
        # 下游只认日志里有 finish 就是发过了。故 dry 一律记 finish-DRY，不进准时率。
        if dry:
            log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\tfinish-DRY\t0s\tDRY RUN，未推送，不计准时率")
            print(f"\n完成（DRY RUN，未推送、不计准时率）：{url}")
            return 0
        # 措施 34：人为确认的重推，在备注里标明，让"故意的"与"手滑的"可区分。
        note = url + ("　｜--force-duplicate 人为确认的重推" if "--force-duplicate" in args else "")
        log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\tfinish\t{el:.1f}s\t{note}")
        # 【措施 59】发布成功后自动落「发布」分段点（2026-12-11）。
        # 背景：stageclock.py 的注释从 v1.0 就写「或者由 publish.py --finish 自动补」，
        # 但本文件里 stageclock 出现 0 次——承诺写在注释里、从未变成调用。
        # 后果是连续 15 天分段计时 0/15：人记不住按，工具又没接上，
        # 而「发布成功」是当天唯一必然发生、且时刻由机器掌握的事件。
        # 只补「发布」一点，不推算其余四环（那四个必须当时按，事后推＝造数据）。
        try:
            sys.path.insert(0, HERE)
            import stageclock as _sc
            _kind = "早报" if "早报" in os.path.basename(src) else (
                "午报" if "午报" in os.path.basename(src) else (
                    "晚报" if "晚报" in os.path.basename(src) else None))
            if _kind and _sc.note_publish(datetime.now().strftime("%Y-%m-%d"), _kind):
                print(f"  ⏱ 分段计时已补：{_kind} 发布")
        except Exception:
            pass  # 计时是旁路，任何异常都不得阻断发布
        print(f"\n完成：{url}")
        # 【收工前自证一步 v2.13】措施 33。与 --stage 那句提醒对称：
        # stage 时喊"还没发"，finish 后让工具自己报"确实发了、几点的"。
        # 目的是让"发了没有"这个问题可以靠一条命令回答，而不是靠回忆。
        # 顺带把准确时刻与是否迟到写在同一屏——迟到不需要去别处翻。
        try:
            status_report(src)
        except Exception:
            pass
        return 0

    # ========== 原全流程（保留兼容） ==========
    if check or no_selfcheck:
        print("\n[1/5] 成稿自检（跳过）")
    else:
        print("\n[1/5] 成稿自检")
        rc = run([py, os.path.join(HERE, "selfcheck.py"), src])
        if rc != 0:
            print("  ！自检未通过（存在 A 级问题），按纪律不得推送。")
            return 1

    ok, url, _ = do_render(src, py)
    if not ok:
        return 1

    print("\n[4/5] 链接验活")
    if dry:
        print("  —— DRY RUN，跳过 ——")
    else:
        ok2, code = verify_url(url)
        if not ok2:
            print(f"  ！链接不可用（{code}），放弃推送，避免发出死链。")
            print(f"    请确认 06_文章页 已发布到 {BASE}")
            return 1
        print("  200 OK")

    if not do_push(src, url, py, dry):
        return 1

    el = time.time() - t_start
    stamp(f"全流程完成，用时 {el:.1f}s")
    # 【全流程也必须记台账 v2.11】2026-12-01 事故。
    # 背景：当晚误用 `--status`（当时未接入）落到本分支，真实推送了一次，
    # 却因为没有 log_timing 而**在台账上完全不存在**——事后再查，
    # 只能看到 21:53:32 那一笔 finish，看不出还有一次重复发送。
    # 发了却不留痕，比发错更麻烦：读者收到两条，数据底座只记一条。
    # 故本分支与 --finish 同等记账；dry 同样记 finish-DRY，不污染准时率。
    log_timing(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{os.path.basename(src)}\t"
               f"{'finish-DRY' if dry else 'finish-FULLFLOW'}\t{el:.1f}s\t{url}")
    print(f"\n完成：{url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())