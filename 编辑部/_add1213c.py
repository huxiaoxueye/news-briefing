from pathlib import Path
p = Path(r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-13.md")
s = p.read_text(encoding="utf-8")
item = (
    "- **全国医疗保障工作会议部署个人医保云建设试点**：国家医保局12月12日消息，2026年全国医疗保障工作会议当日召开，"
    "要求加强医保数据归集与治理，深入推进个人医保云试点建设，加快建设医保影像云，推动数字赋能医保管理、经办服务及健康科技进步。"
    "（来源：[国家医疗保障局](https://www.nhsa.gov.cn/art/2026/12/12/art_14_23635.html)｜发布：12月12日）\n\n"
)
assert "## 四、行业动态" in s
assert "个人医保云" not in s
s = s.replace("---\n\n## 四、行业动态", item + "---\n\n## 四、行业动态", 1)
s = s.replace("31条唯一链接均返回 200", "32条唯一链接均返回 200", 1)
p.write_text(s, encoding="utf-8")
print("OK", len(s))
