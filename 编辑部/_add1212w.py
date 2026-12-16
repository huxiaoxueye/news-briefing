# -*- coding: utf-8 -*-
import io
p = "05_归档/2026-12/新闻晚报_2026-12-12.md"
s = io.open(p, encoding="utf-8").read()
anchor = "## 九、国际新闻\n\n"
item = ("- **比利时首相德韦弗向国王提交辞呈，因预算谈判无共识**：比利时首相巴尔特·德韦弗12日前往王宫，"
        "向国王菲利普提交辞呈。他当天早些时候告诉执政联盟各党派领导人，由于各方未能就未来几年的预算达成基本共识，"
        "认为已无法继续推进工作，决定辞职。这是欧洲政坛当日出现的重大变局。（来源：[新华社]"
        "(https://www.news.cn/world/20261212/1d2f8a9b84ef4c66995718641f576c1b/c.html)｜发布：12月12日）\n\n")
assert s.count(anchor) == 1, s.count(anchor)
s = s.replace(anchor, anchor + item, 1)
# 声明链接数 48 -> 49
s = s.replace("（48条唯一链接均返回 200）", "（49条唯一链接均返回 200）")
io.open(p, "w", encoding="utf-8").write(s)
print("已补入比利时首相辞呈条")
