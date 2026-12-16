# -*- coding: utf-8 -*-
"""措施 59 边界样本：注释里承诺的自动补点，从未变成调用

依据《编务学习与能力提升机制》1.2：能机检的写进代码，并用边界样本验证
（至少 10 组，须含"应保留"的正向样本防误杀）。

被测：
    stageclock.note_publish()        —— publish.py --finish 成功后自动落「发布」点
    publish.py 的接入块是否真的存在  —— 注释承诺 vs 代码调用的一致性

背景（2026-12-11）：
    stageclock.py 第 20 行从 v1.0 起就写着：
        python stageclock.py mark 早报 发布   # 或者由 publish.py --finish 自动补
    但 `grep -c stageclock publish.py` = **0**。
    当天三刊 finish 全部成功（08:00:05／12:30:04／21:00:12，日志 59 笔 finish），
    而 stageclock_2026-12-11.json 里只有一个「午报 采集 11:52:58」。
    全月三个文件、各 1 个点，连续 15 天 0/15。

    这不是"人忘了按"——是**文件之间的承诺没人校验**：
    注释说"A 会自动做 B"，而 A 里查不到 B 的任何痕迹，
    没有任何工具在问这句话是否成立。与措施 54（算了不用）、
    措施 57（印了不判）同族第 6 段：**承诺被写下来，却不被执行位校验**。

判据：
    · note_publish 只写「发布」一点，绝不推算其余四环（事后推＝造数据）
    · 幂等：已有「发布」保留首次，不覆盖
    · 刊别认不出（None）时不动数据，返回 False
    · 任何异常静默吞掉（计时是旁路，不得阻断发布），但由 daybrief 的 n/5 暴露
    · publish.py 中必须实际引用 stageclock.note_publish

分组：
  A 今日实况（补点前后必须按秒复现）
  B 正向防误杀（该补的要补上、已有不许覆盖）
  C 边界（None／空刊别／坏 JSON／重复调用）
  D 一致性（注释承诺 vs 代码调用）
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import stageclock  # noqa: E402

STAGES = ["采集", "写作", "压缩", "核查", "发布"]


class Base(unittest.TestCase):
    """把 stageclock.TMP 指到临时目录，绝不碰真实 07_临时。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="clock59_")
        self._orig = stageclock.TMP
        stageclock.TMP = self.tmp

    def tearDown(self):
        stageclock.TMP = self._orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, day, data):
        p = os.path.join(self.tmp, f"stageclock_{day}.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)

    def read(self, day):
        p = os.path.join(self.tmp, f"stageclock_{day}.json")
        if not os.path.isfile(p):
            return None
        return json.load(open(p, encoding="utf-8"))

    def count(self, day, paper):
        d = self.read(day) or {}
        rec = d.get(paper) or {}
        return len([s for s in STAGES if isinstance(rec.get(s), str)])


class TestToday(Base):
    """A 今日实况：午报只有采集一个点，补发布后变 2/5。"""

    def test_A1_today_real_file_has_only_collect(self):
        """A1 复现今日实况：只有「午报 采集 11:52:58」。"""
        self.write("2026-12-11", {"午报": {"采集": "11:52:58"}})
        self.assertEqual(self.count("2026-12-11", "午报"), 1)
        self.assertNotIn("发布", (self.read("2026-12-11") or {}).get("午报", {}))

    def test_A2_note_publish_fills_exactly_one_point(self):
        """A2 补点只增「发布」，采集保持原值，总数 1→2。"""
        self.write("2026-12-11", {"午报": {"采集": "11:52:58"}})
        ok = stageclock.note_publish("2026-12-11", "午报", at="12:30:04")
        self.assertTrue(ok)
        rec = self.read("2026-12-11")["午报"]
        self.assertEqual(rec["采集"], "11:52:58")
        self.assertEqual(rec["发布"], "12:30:04")
        self.assertEqual(self.count("2026-12-11", "午报"), 2)

    def test_A3_does_not_invent_middle_stages(self):
        """A3 关键：绝不顺带编出写作／压缩／核查——缺仍是缺。"""
        self.write("2026-12-11", {"午报": {"采集": "11:52:58"}})
        stageclock.note_publish("2026-12-11", "午报", at="12:30:04")
        rec = self.read("2026-12-11")["午报"]
        for s in ("写作", "压缩", "核查"):
            self.assertNotIn(s, rec, f"{s} 不许被推算出来")

    def test_A4_today_three_papers_all_get_publish(self):
        """A4 三刊各补一次，1/15 → 4/15（三刊各 1 点采集 + 1 点发布，午报原有点）。"""
        self.write("2026-12-11", {"午报": {"采集": "11:52:58"}})
        stageclock.note_publish("2026-12-11", "早报", at="08:00:05")
        stageclock.note_publish("2026-12-11", "午报", at="12:30:04")
        stageclock.note_publish("2026-12-11", "晚报", at="21:00:12")
        d = self.read("2026-12-11")
        self.assertEqual(d["早报"]["发布"], "08:00:05")
        self.assertEqual(d["晚报"]["发布"], "21:00:12")
        total = sum(len([s for s in STAGES if s in d[p]]) for p in ("早报", "午报", "晚报"))
        self.assertEqual(total, 4)


class TestPositive(Base):
    """B 正向防误杀：该写的写进去，已有的不许被改。"""

    def test_B1_creates_file_when_absent(self):
        """B1 当天无 json 文件时，应新建而不是报错。"""
        self.assertIsNone(self.read("2026-12-11"))
        ok = stageclock.note_publish("2026-12-11", "早报", at="08:00:05")
        self.assertTrue(ok)
        self.assertEqual(self.read("2026-12-11")["早报"]["发布"], "08:00:05")

    def test_B2_keeps_first_publish_on_duplicate(self):
        """B2 已有「发布」再补一次，保留首次（重推不改首推时刻）。"""
        self.write("2026-12-11", {"晚报": {"发布": "21:00:12"}})
        ok = stageclock.note_publish("2026-12-11", "晚报", at="21:12:30")
        self.assertFalse(ok)
        self.assertEqual(self.read("2026-12-11")["晚报"]["发布"], "21:00:12")

    def test_B3_preserves_other_papers(self):
        """B3 补午报不许动早报／晚报的既有记录。"""
        self.write("2026-12-11", {"早报": {"采集": "07:00:00", "发布": "08:00:05"},
                                 "晚报": {"采集": "20:00:00"}})
        stageclock.note_publish("2026-12-11", "午报", at="12:30:04")
        d = self.read("2026-12-11")
        self.assertEqual(d["早报"]["发布"], "08:00:05")
        self.assertEqual(d["晚报"]["采集"], "20:00:00")
        self.assertIn("发布", d["午报"])

    def test_B4_preserves_filler_work_log(self):
        """B4 「返工」这类附加键不许被写没。"""
        self.write("2026-12-11", {"早报": {"采集": "07:00:00",
                                          "返工": ["发布@07:58:00"]}})
        stageclock.note_publish("2026-12-11", "早报", at="08:00:05")
        rec = self.read("2026-12-11")["早报"]
        self.assertEqual(rec["返工"], ["发布@07:58:00"])
        self.assertEqual(rec["发布"], "08:00:05")

    def test_B5_default_time_is_now_format(self):
        """B5 不传 at 时用当前时刻，格式必须是 HH:MM:SS。"""
        stageclock.note_publish("2026-12-11", "早报")
        t = self.read("2026-12-11")["早报"]["发布"]
        self.assertRegex(t, r"^\d{2}:\d{2}:\d{2}$")


class TestBoundary(Base):
    """C 边界与脏输入。"""

    def test_C1_none_paper_is_noop(self):
        """C1 刊别认不出（None）时不动数据。"""
        self.write("2026-12-11", {"早报": {"采集": "07:00:00"}})
        self.assertFalse(stageclock.note_publish("2026-12-11", None))
        self.assertEqual(self.count("2026-12-11", "早报"), 1)

    def test_C2_empty_string_paper_is_noop(self):
        """C2 空串刊别同样不动。"""
        self.assertFalse(stageclock.note_publish("2026-12-11", ""))
        self.assertIsNone(self.read("2026-12-11"))

    def test_C3_corrupt_json_does_not_raise(self):
        """C3 坏 JSON：吞异常返回 False，不得让发布流程崩掉。"""
        p = os.path.join(self.tmp, "stageclock_2026-12-11.json")
        with open(p, "w", encoding="utf-8") as f:
            f.write("{ this is not json")
        self.assertFalse(stageclock.note_publish("2026-12-11", "早报", at="08:00:05"))

    def test_C4_accepts_full_paper_name(self):
        """C4 传「新闻早报」也应被认成「早报」，与 judge_paper 一致。"""
        stageclock.note_publish("2026-12-11", "新闻早报", at="08:00:05")
        self.assertEqual(self.read("2026-12-11")["早报"]["发布"], "08:00:05")

    def test_C5_unknown_paper_creates_own_key(self):
        """C5 认不出的刊别按原名建键，不串到别的刊上。"""
        self.write("2026-12-11", {"早报": {"采集": "07:00:00"}})
        stageclock.note_publish("2026-12-11", "号外", at="10:00:00")
        d = self.read("2026-12-11")
        self.assertEqual(d["号外"]["发布"], "10:00:00")
        self.assertNotIn("发布", d["早报"])


class TestContract(Base):
    """D 一致性：注释承诺的调用必须真的存在于 publish.py。"""

    def test_D1_publish_py_references_stageclock(self):
        """D1 publish.py 必须实际引用 stageclock（本措施的核心断言）。"""
        src = open(os.path.join(ROOT, "publish.py"), encoding="utf-8").read()
        self.assertIn("import stageclock", src,
                      "注释承诺了自动补点，publish.py 里必须真有调用")
        self.assertIn("note_publish", src)

    def test_D2_docstring_promise_and_code_agree(self):
        """D2 stageclock.py 文档里写了「publish.py --finish 自动补」，
        则 publish.py 必须调 note_publish——两句话不许各说各的。"""
        doc = open(os.path.join(ROOT, "stageclock.py"), encoding="utf-8").read()
        if "publish.py --finish 自动补" in doc:
            pub = open(os.path.join(ROOT, "publish.py"), encoding="utf-8").read()
            self.assertIn("note_publish", pub)

    def test_D3_daybrief_counts_the_new_point(self):
        """D3 daybrief 的分段计数必须认「发布」点（读数端与写端同一套环节名）。"""
        import daybrief
        self.write("2026-12-11", {"早报": {"采集": "07:00:00", "发布": "08:00:05"}})
        orig = daybrief.TMP
        daybrief.TMP = self.tmp
        try:
            cs = daybrief.clock_state("2026-12-11")
            self.assertEqual(cs["早报"]["已记"], 2)
            self.assertIn("发布", cs["早报"]["点"])
        finally:
            daybrief.TMP = orig


if __name__ == "__main__":
    unittest.main(verbosity=2)