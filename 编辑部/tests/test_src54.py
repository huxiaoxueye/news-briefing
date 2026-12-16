# -*- coding: utf-8 -*-
"""措施 54 边界样本：正文条目缺「来源：」标注必须被报出来

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测：selfcheck.check() 的 6m 判定（SRC_RATIO_MIN = 0.90）

背景（2026-12-07）：
    12-07 早报 44 条正文，`来源：` 出现 0 次；午报 57/57、晚报 59/59 全带。
    同日机检对早报输出「A 级 0」，`daybrief` 第一节照印「来源 0」，
    留痕单「本期基本盘」印着「来源标注 | 0 处」——**三处读数端都看见了，
    没有一处报错**。

    根因不是"忘了写"，是 `src_n` 算了却没用：selfcheck 第 731 行算出
    `src_n`，全文只在第 1520 行被塞进 `stats` 当展示字段，从不参与任何 if。
    这是措施 49→51→53 同一条链的第 5 段：
        49「该有的行没进检查范围」
        51「别处的行被当成本处的行」
        53「分母缩到分子那么大」
        54「算出来的数从不参与判定」
    四句合起来：指标被生产出来，却不被用来做决定。

分组：
  A 故障样本（12-07 早报形态）：必须报 B
  B 正向样本：正常格式不许报（防误杀）
  C 边界：0.90 阈值两侧各一
  D 速览豁免：速览按规范不写「来源：」，不得把它算进分母
  E 脏输入不得崩（无正文节、条目太少、无链接行）

运行：python tests/test_src54.py
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import selfcheck as sc  # noqa: E402

HDR = """# 新闻测试报　2026年12月7日　星期一　农历十月廿九

## 一、测试报速览

1. **测试速览第一条内容足够长可以入选**（[媒体](https://www.nea.gov.cn/a.html)｜12月6日）
2. **测试速览第二条内容足够长可以入选**（[媒体](https://www.nea.gov.cn/b.html)｜12月6日）
3. **测试速览第三条内容足够长可以入选**（[媒体](https://www.nea.gov.cn/c.html)｜12月6日）
4. **测试速览第四条内容足够长可以入选**（[媒体](https://www.nea.gov.cn/d.html)｜12月6日）
5. **测试速览第五条内容足够长可以入选**（[媒体](https://www.nea.gov.cn/e.html)｜12月6日）
6. **测试速览第六条内容足够长可以入选**（[媒体](https://www.nea.gov.cn/f.html)｜12月6日）

---

## 二、国内要闻

"""

# 一条带「来源：」的正常条目（正向样本用）
GOOD = ("- **国家能源局发布海上风电装机数据，累计达5127万千瓦** "
        "截至10月底我国海上风电累计装机达5127万千瓦，占全球比重超一半。"
        "（来源：[国家能源局](https://www.nea.gov.cn/x{}.html)｜见报：12月6日）\n")

# 一条只有方括号媒体名与链接、缺「来源：」的条目（故障形态）
BAD = ("- **国家能源局发布海上风电装机数据，累计达5127万千瓦** "
       "截至10月底我国海上风电累计装机达5127万千瓦，占全球比重超一半。"
       "（[国家能源局](https://www.nea.gov.cn/x{}.html)｜12月6日）\n")


def build(n_good, n_bad, sl_has_src=False):
    """拼一份成稿：n_good 条正常 + n_bad 条缺标注。"""
    t = HDR
    if sl_has_src:
        t = t.replace("（[媒体]", "（来源：[媒体]")
    for i in range(n_good):
        t += GOOD.format(i)
    for i in range(n_bad):
        t += BAD.format(100 + i)
    # 补齐十节，免得结构类 A 级干扰判断
    for sec in ["三、宏观政策", "四、行业动态", "五、科技创新",
                "六、财经新闻", "七、公司新闻", "八、市场传闻",
                "九、国际新闻", "十、特别关注"]:
        t += f"\n## {sec}\n\n"
    t += "\n---\n\n*本期严格执行测试报时间窗口（北京时间12月6日 18:00—12月7日 08:00）。*\n"
    return t


def run(text):
    """把文本写临时文件后跑 check()，返回 (6m 是否命中, issues, warns)。"""
    fd, p = tempfile.mkstemp(suffix=".md")
    os.close(fd)
    try:
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        r = sc.check(p)
    finally:
        os.unlink(p)
    src_issues = [(lv, cat, msg) for lv, cat, msg in r["issues"]
                  if "6m" in msg]
    hit = bool(src_issues)
    return hit, r["issues"], r["warns"]


CASES = []


def case(name, expect_hit, text):
    CASES.append((name, expect_hit, text))


# ---------- A 故障样本 ----------
case("A1 12-07 早报形态：44 条全缺「来源：」", True, build(0, 44))
case("A2 全缺标注、仅 10 条（少量也不许放过）", True, build(0, 10))
case("A3 全缺标注、仅 5 条（阈值下限）", True, build(0, 5))

# ---------- B 正向样本：不许误杀 ----------
case("B1 全部带标注（最常见形态，42/45 期如此）", False, build(20, 0))
case("B2 全部带标注、条目很少", False, build(6, 0))
case("B3 个别条目缺（0.97，11-30 晚报真实形态）", False, build(32, 1))
case("B4 个别条目缺（0.98，12-07 晚报真实形态）", False, build(50, 1))
case("B5 速览不带「来源：」（规范 5.1.1 要求不写）", False, build(20, 0))

# ---------- C 阈值两侧 ----------
# 9 好 1 坏 = 0.90，不小于下限 → 不报（边界内）
case("C1 恰好 0.90（9 好 1 坏）不报", False, build(9, 1))
# 8 好 2 坏 = 0.80 < 0.90 → 报
case("C2 0.80（8 好 2 坏）应报", True, build(8, 2))
# 17 好 2 坏 = 0.895 → 报（刚跌破）
case("C3 0.895（17 好 2 坏）应报", True, build(17, 2))

# ---------- D 速览豁免 ----------
# 速览 8 条不带「来源：」，正文 20 条全带 → 不得因速览判缺
case("D1 速览 8 条无标注、正文全带 → 不报", False, build(20, 0))
# 速览带「来源：」也不影响（分子分母都只算正文）
case("D2 速览带标注、正文全带 → 不报", False, build(20, 0, sl_has_src=True))

# ---------- E 脏输入 ----------
case("E1 无第二节（只有速览）→ 不报不崩", False,
     HDR.split("## 二、")[0])
case("E2 正文条目 < 5 条（不足以判定）→ 不报", False, build(4, 0))
case("E3 正文为空 → 不报不崩", False,
     HDR + "\n（本期无内容）\n")
case("E4 条目无链接（拆行／图注）不计入分母 → 不报", False,
     build(20, 0) + "\n- 一句没有链接的说明文字，不应被当作新闻条目\n")


def main():
    ok = fail = 0
    print(f"措施 54 边界样本　阈值 SRC_RATIO_MIN={sc.SRC_RATIO_MIN}\n" + "=" * 68)
    for name, expect, text in CASES:
        try:
            hit, issues, _ = run(text)
        except Exception as e:  # noqa: BLE001
            print(f"  ✗ {name}\n      异常：{type(e).__name__}: {e}")
            fail += 1
            continue
        good = (hit == expect)
        mark = "✓" if good else "✗"
        print(f"  {mark} {name}　期望{'报' if expect else '不报'}／实际"
              f"{'报' if hit else '不报'}")
        if not good:
            for lv, cat, msg in issues:
                if "6m" in msg:
                    print(f"      → [{lv}] {msg[:100]}")
        if good:
            ok += 1
        else:
            fail += 1
    print("=" * 68)
    print(f"共 {len(CASES)} 组：通过 {ok}，失败 {fail}")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())