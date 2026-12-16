# -*- coding: utf-8 -*-
"""改写措施 62 名称，避开与 56 的同义重复（Jaccard 字符重合 >55%）"""
import io
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(BASE, "04_模板", "04_错情台账.md")
t = io.open(P, encoding="utf-8").read()

OLD = ("**三问内容写对了、位置写错了：两行三问追加到「四、月度小结」，"
       "两套现成判据都看不见**——12-14 早／午两行三问 6 列、日期刊次齐全，"
       "落在文末四节；`daybrief` 按二节扫报「三问 0 期缺 2 期」，"
       "`--ontime` 措施 56 只扫一／二两节报「0 行错位」，"
       "各自都对，合起来的读法却是「今天三问没写」——人若去补写，"
       "补出来的重复行又会让累计再错一次")
NEW = ("**守卫的扫描边界本身错了：两行三问整段落到「四、月度小结」，"
       "两个读数端却都报干净**——12-14 早／午两行 6 列三问附在文末四节的 2 列表后面，`daybrief` 只认二节、"
       "措施 56 只查一／二节内的列数，两者都看不见范围外的行，一个报「三问缺 2 期」、一个报「错位 0 行」。"
       "边界外的记录等于不存在；若据此补写，重复行会把累计再次带偏")

assert OLD in t, "未找到旧名称"
t = t.replace(OLD, NEW, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("措施 62 名称已改写")
