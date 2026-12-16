#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
回归测试：draftcheck 与 selfcheck 口径一致性
=============================================
运行：python tests/test_draftcheck_parity.py

【这个测试为什么存在】
draftcheck.py 是 2026-12-04 新建的起草期工具。写它的当天，
我在"口径分家"这件事上连栽三次：

  ① 项目符号算进字数 → selfcheck 报 199、draftcheck 报 200
  ② 章节正则用 `^##`，selfcheck 用 `^#{2,3}`
  ③ 超限判据用 `>=`，selfcheck 用 `>`

三次都是**真实稿上碰巧没暴露、全靠我事后才发现**。
而"我保证写对了"是句空话——所以 draftcheck 内置了 --selftest，
本测试则负责保证那个自检**本身没被改坏**。

【最关键的一条教训：自检必须验证工具的真实输出】
--selftest 第二层初版用 `v > cap` 自己重算超限集合，
而不是读 analyze() 实际产出的 problems。
于是把判据改坏成 `>=` 后，自检照样报"一致"——
**它验的是"按 selfcheck 的判据算会怎样"，不是"本脚本实际怎么判"**。
自检验的不是工具的真实输出，就等于没验。
本测试用负向样本专门盯这一条：改坏判据后，自检必须报错。

判定标准：
  正向：--selftest 返回 0
  负向：改坏字数 / 判据 / 章节正则后，--selftest 必须返回 1
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
TARGET = os.path.join(BASE, "draftcheck.py")

FAIL = []


def run_selftest(script_path):
    r = subprocess.run([sys.executable, script_path, "--selftest"],
                       capture_output=True, text=True, cwd=BASE)
    return r.returncode, r.stdout


def broken(tmpdir, patch):
    """复制一份 draftcheck.py 并打上破坏补丁，返回路径。"""
    dst = os.path.join(tmpdir, "draftcheck.py")
    shutil.copy(TARGET, dst)
    s = open(dst, encoding="utf-8").read()
    for old, new in patch:
        if old not in s:
            FAIL.append(f"补丁未命中（脚本已改动？）：{old[:50]}")
            return None
        s = s.replace(old, new)
    open(dst, "w", encoding="utf-8", newline="\n").write(s)
    return dst


def main():
    # ---------- 正向 ----------
    rc, out = run_selftest(TARGET)
    if rc != 0:
        FAIL.append(f"正向失败：--selftest 应返回 0，实得 {rc}\n{out}")
    else:
        print("  ✓ 正向：当前口径与 selfcheck 一致")

    tmp = tempfile.mkdtemp(prefix="dc_parity_")
    try:
        cases = [
            ("字数口径改坏（+1）",
             [("            n = plain_len(s)", "            n = plain_len(s) + 1")]),
            ("超限判据改成 >=",
             [("            if not is_skim and n > cap:",
               "            if not is_skim and n >= cap:")]),
            ("章节正则改坏",
             [('SEC_RE = re.compile(r"^#{2,3}\\s*',
               'SEC_RE = re.compile(r"^#{4}\\s*')]),
        ]
        for name, patch in cases:
            p = broken(tmp, patch)
            if not p:
                continue
            rc, out = run_selftest(p)
            if rc == 1:
                print(f"  ✓ 负向「{name}」：自检正确报错")
            else:
                FAIL.append(f"负向「{name}」：自检应返回 1，实得 {rc}——"
                            f"说明自检没有绑定工具的真实输出\n{out[:400]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("-" * 60)
    if FAIL:
        print(f"✗ {len(FAIL)} 项失败：")
        for f in FAIL:
            print("   ", f)
        return 1
    print("✓ 全部通过：口径一致性自检有效，且能抓住三类分家")
    return 0


if __name__ == "__main__":
    sys.exit(main())
