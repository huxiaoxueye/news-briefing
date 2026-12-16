# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **财政部拟12月4日第二次续发"
add = """- **经国务院同意，国家发展改革委、民政部、国家卫生健康委、教育部印发《"一老一小"服务体系建设实施方案》，提出到2030年养老机构护理型床位占比达73%、社区养老服务机构和设施覆盖率达70%，3岁以下婴幼儿入托率较2025年提高6个百分点。** 方案明确改造升级2000个建成时间较长的公办养老机构，支持养老托育机构应用智能管理与智慧消防安防系统；相关解读11月30日披露。（来源：[昆山市人民政府](https://www.ks.gov.cn/kss/zcjd/202611/186fdbb9523c4899b48b633826ce3cba.shtml)｜时间：11月30日）

"""
assert anchor in s, "anchor missing"
assert "一老一小" not in s
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))