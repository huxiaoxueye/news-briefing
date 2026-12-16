#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编辑部字数口径单一来源  textmetric.py  v1.0  （2026-12-04 措施 36）
================================================================
只做一件事：**把"一条多少字"这个口径定死在一处，谁都不许再抄。**

为什么需要这个模块
----------------------------------------------------------------
12-04 早报迟 48 分钟。查原因不是写得慢，是写了 5 个一次性补丁脚本
（`add1204.py`、`add2_1204.py`…`add5_1204.py`）逐个试，每轮跑一次 stage。
而这 5 个脚本开头都抄了同一段四行正则：

    plain = re.sub(r"[（(]\\s*\\[[^\\]]*\\]\\([^)]*\\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\\s*\\[[^\\]]*\\]\\([^)]*\\)\\s*[）)]", "", it)
    plain = re.sub(r"\\[([^\\]]*)\\]\\([^)]*\\)", r"\\1", plain)
    plain = re.sub(r"\\*\\*|__|[*`>]", "", plain)

它们必须和 `selfcheck.py` 的 8k／速览口径**逐字一致**——抄错一个字符，
机检就会打回，于是重跑一轮 stage。07_临时 里 198 个一次性脚本，
大量是这个形态：**同一段口径抄了 198 遍，每次都可能抄错。**

这就是"改一点就跑一次 stage"的总根源：没有可导入的函数，
就只能复制粘贴；复制粘贴就会漂移；漂移就会被机检打回；
被打回就再来一轮。四轮返工是这么来的，不是编辑手慢。

口径定义（与 selfcheck.py 8k／速览完全一致）
----------------------------------------------------------------
  1. 剔除整段来源标注：`（[媒体](链接)｜时间）` 这类括号包裹的引用
  2. 剔除链接语法本身，保留链接文字：`[文字](url)` → `文字`
  3. 剔除 Markdown 强调符号：`**` `__` `*` `` ` `` `>`
  4. 剔除所有空白后数长度

注意第 1 步和第 2 步的顺序不能颠倒：先脱整段来源标注，
再把剩余的裸链接还原成文字。反过来会把来源标注里的链接文字留下。

门限（供各脚本引用，不要各自硬编码）
----------------------------------------------------------------
  速览　　：40—70 字，>80 为硬上限
  正文二至九节：≤200 字
  第十节特别关注：≤250 字（该节须承载"事实＋判断"两层）

用法
----------------------------------------------------------------
  作为模块导入（推荐）：
      from textmetric import plain_len, item_chars
      n = item_chars("**标题**：正文…（来源：[媒体](url)｜12:00）")

  命令行自测（写作时随手量一条）：
      python textmetric.py "**标题**：正文…"
      python textmetric.py --demo
"""
import re
import sys

VERSION = "v1.0"

# ---- 门限：各脚本从这里取，不要各自硬编码 ----
SPEED_MIN, SPEED_MAX, SPEED_HARD = 40, 70, 80     # 速览
BODY_MAX = 200                                     # 正文二至九节
FOCUS_MAX = 250                                    # 第十节 特别关注

# ---- 口径实现：selfcheck.py 8k 与速览共用同一套 ----
_RE_SRC = re.compile(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]")
_RE_SRC2 = re.compile(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]")
_RE_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_RE_MD = re.compile(r"\*\*|__|[*`>]")
_RE_WS = re.compile(r"\s")


def strip_plain(text):
    """按统一口径把一条内容洗成纯正文（不含来源标注、链接语法、强调符号）。"""
    s = _RE_SRC.sub("", text)
    s = _RE_SRC2.sub("", s)
    s = _RE_LINK.sub(r"\1", s)
    s = _RE_MD.sub("", s)
    return s


def plain_len(text):
    """统一口径下的字数（剔除空白）。"""
    return len(_RE_WS.sub("", strip_plain(text)))


# 兼容 07_临时 里 198 个脚本抄的函数名，改完可平滑替换
def cnt(text):
    return plain_len(text)


def item_chars(item):
    """量一条条目（速览或正文），返回 (字数, 是否超上限, 上限值)。"""
    n = plain_len(item)
    return n, n > BODY_MAX, BODY_MAX


def speed_chars(item):
    """量一条速览，返回 (字数, 判定)。判定：ok / 超规范 / 超硬上限 / 不足。"""
    n = plain_len(item)
    if n > SPEED_HARD:
        return n, "超硬上限"
    if n > SPEED_MAX:
        return n, "超规范"
    if n < SPEED_MIN:
        return n, "不足"
    return n, "ok"


def main():
    args = sys.argv[1:]
    if not args or "--demo" in args:
        print(f"textmetric.py {VERSION}　字数口径自测")
        print("=" * 60)
        samples = [
            ("速览（合规）",
             "**央行开展1800亿元逆回购操作**，公开市场净投放1500亿元，"
             "短端资金利率明显回落。（来源：[央行](http://x.cn/a)｜09:20）"),
            ("速览（超规范）",
             "**国务院印发《关于深入实施以人为本的新型城镇化战略五年行动计划的通知》**，"
             "提出常住人口城镇化率到2029年接近70%，明确四项重点任务与配套保障措施。"
             "（来源：[中国政府网](http://x.cn/b)｜10:05）"),
            ("正文（含链接文字计入）",
             "工信部数据显示，1—10月软件业务收入132352亿元，同比增长13.2%。"
             "其中信息技术服务收入占比最高。[详情见工信部官网](http://x.cn/c)"),
        ]
        for label, s in samples:
            n, verdict = speed_chars(s)
            print(f"  {label}：{n} 字 → {verdict}")
        print("\n门限：速览 40—70（硬上限 80）｜正文 ≤200｜特别关注 ≤250")
        return 0
    for a in args:
        n = plain_len(a)
        print(f"{n} 字")
    return 0


if __name__ == "__main__":
    sys.exit(main())
