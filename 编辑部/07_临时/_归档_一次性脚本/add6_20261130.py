# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

# 插在「四、行业动态」首条之前（而非节标题之前）
anchor = "- **交通运输部披露，1—10月新能源重卡渗透率39.8%"
add = """- **教育部办公厅印发《中小学生人工智能素养框架（2026年版）》，构建价值观、知识、技能、思维四个维度共12项指标，分小学、初中、高中三段提出要求。** 该文件11月30日对外公布，要求将学生人工智能素养纳入教育质量评估体系与学生综合素质评价体系，建立分学段、分层级的常态化监测机制；小学侧重感知体验、初中侧重理解应用、高中侧重综合创新。（来源：[教育部](https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/202611/t20261130_1460032.html)｜时间：11月30日）

"""
assert anchor in s, "anchor missing"
assert "中小学生人工智能素养框架" not in s, "already added"
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))