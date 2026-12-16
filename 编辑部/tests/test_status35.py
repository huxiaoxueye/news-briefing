# -*- coding: utf-8 -*-
"""措施 35 边界样本：台账 status 的"写端—读端"必须一一对应

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测函数：daybrief.classify_action(action) -> 语义标签

背景（2026-12-03，一天连撞两例）：
    ①21:00:19、21:00:28 两笔 `finish-FAILED`（微信 ret -2，读者零收到），
      daybrief 读成「无发布记录」——把已发生的推送故障记成"从来没跑过 finish"。
      两者处置相反：故障是通道问题（再推一次），没跑是流程问题（补全链路）。
    ②11-25 21:15:37 那笔 `finish(补推)`（真发出去了，晚 15 分），
      同样读成「无发布记录」——把成功发布记成欠发布，一欠就是 8 天。
    共同根因：**写端加了 status，读端只认字面 `finish`**。
    这是本月第三次同型（前两次：trace.py 生成端/读数端、publish.py 的 finish-DRY）。

七类样本：
  A 当天两例（必须归对）——本条要防的就是它
  B 已知状态词全覆盖——现在台账里已出现的 9 个词一个不许漏
  C 正向样本：真发布不得被误判成失败/未知——防误杀
  D 未知词必须落 unknown，不许静默进 finish 或 stage
  E 脏输入不得崩
  F 与 publish.py --status 的分组口径一致
  G 真实台账回放：全量 status 词逐个过一遍

运行：python tests/test_status35.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import daybrief as db  # noqa: E402

CASES = [
    # (编号, 说明, 输入, 期望, 类别)
    ("01", "12-03 晚报实况：推送失败，读者零收到——旧版读成「无发布记录」",
     "finish-FAILED", "failed", "A 当天两例"),
    ("02", "11-25 晚报实况：补推成功（晚 15 分）——旧版读成「无发布记录」，欠了 8 天",
     "finish(补推)", "finish", "A 当天两例"),

    ("03", "正常发布：台账里 33 笔的主力形态",
     "finish", "finish", "B 已知词全覆盖"),
    ("04", "全流程分支（publish.py 一键跑完）",
     "finish-FULLFLOW", "finish", "B 已知词全覆盖"),
    ("05", "push_card 直调成功（午报常用）",
     "finish-DIRECT", "finish", "B 已知词全覆盖"),
    ("06", "演练：验证动作不得污染准时率（措施 31）",
     "finish-DRY", "dry", "B 已知词全覆盖"),
    ("07", "留痕门禁拦截：8 笔，是「没发」而不是「发了」",
     "finish-BLOCKED-TRACE", "blocked", "B 已知词全覆盖"),
    ("08", "早发拦截",
     "finish-BLOCKED", "blocked", "B 已知词全覆盖"),
    ("09", "成稿↔页面不同步拦截",
     "finish-BLOCKED-SYNC", "blocked", "B 已知词全覆盖"),
    ("10", "手工补记的重复推送：确已送达，但非首次，不能判守时",
     "finish-DUP-MANUAL", "duplicate", "B 已知词全覆盖"),
    ("11", "stage：只是渲染，读者收不到任何东西",
     "stage", "stage", "B 已知词全覆盖"),

    ("12", "正向：DRY 不得被当成真发布——若归 finish 会造出假准时率",
     "finish-DRY", "dry", "C 正向防误杀"),
    ("13", "正向：BLOCKED 不得被当成发布——09:59 被拦后 10:30 才算真发",
     "finish-BLOCKED", "blocked", "C 正向防误杀"),
    ("14", "正向：正常 finish 不得因为带了秒级后缀就被判未知",
     "finish ", "finish", "C 正向防误杀"),

    ("15", "未知词：将来加的新状态，必须落 unknown 并进异常清单",
     "finish-RETRY-PENDING", "unknown", "D 未知词"),
    ("16", "未知词：拼错的 status 不许静默混进 stage",
     "stag", "unknown", "D 未知词"),
    ("17", "未知词：中文描述误入第三列的脏行",
     "推送未成功", "unknown", "D 未知词"),

    ("18", "脏输入：空串不得崩",
     "", "unknown", "E 脏输入"),
    ("19", "脏输入：None 不得崩",
     None, "unknown", "E 脏输入"),
    ("20", "脏输入：纯空白",
     "   ", "unknown", "E 脏输入"),

    ("21", "口径一致：publish.py 认 finish 为已发布，此处必须同判",
     "finish", "finish", "F 口径一致"),
    ("22", "口径一致：publish.py 的 failed 分支要「再推一次」，此处必须同判",
     "finish-FAILED", "failed", "F 口径一致"),
]

# G 类：真实台账里出现过的全部 status（2026-12-03 实测 cut -f3 | sort -u）
LIVE_WORDS = {
    "stage": "stage", "finish": "finish", "finish-BLOCKED-TRACE": "blocked",
    "finish-DRY": "dry", "finish-BLOCKED": "blocked", "finish-FAILED": "failed",
    "finish-DUP-MANUAL": "duplicate", "finish-BLOCKED-SYNC": "blocked",
    "finish(补推)": "finish",
}


def main():
    bad = 0
    print(f"措施 35 边界样本　共 {len(CASES)} 组 + 真实台账回放 {len(LIVE_WORDS)} 组")
    print("=" * 68)
    for no, desc, inp, want, cat in CASES:
        got = db.classify_action(inp)
        ok = got == want
        if not ok:
            bad += 1
        print(f"  {no} [{'✓' if ok else '✗'}] {cat}　{desc}")
        if not ok:
            print(f"       输入 {inp!r}　期望 {want}　实得 {got}")

    print("-" * 68)
    print("G 真实台账回放（2026-12-03 全量 status 词）")
    for w, want in LIVE_WORDS.items():
        got = db.classify_action(w)
        ok = got == want
        if not ok:
            bad += 1
        print(f"  [{'✓' if ok else '✗'}] {w:24s} → {got}")
        if not ok:
            print(f"       期望 {want}　实得 {got}")

    print("=" * 68)
    total = len(CASES) + len(LIVE_WORDS)
    if bad:
        print(f"✗ {bad}/{total} 组失败")
        return 1
    print(f"✅ {total}/{total} 组全通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())