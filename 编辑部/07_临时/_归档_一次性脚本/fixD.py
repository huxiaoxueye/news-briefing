# -*- coding: utf-8 -*-
import io, re
p = r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部\05_归档\2026-12\新闻早报_2026-12-03.md"
t = io.open(p, encoding="utf-8").read()

# 速览：把「中老铁路」换回「中办国办基础教育意见」——教育意见是当日头条级必采①
m = re.search(r"8\. \*\*\u4e5d\u90e8\u95e8[^\n]*\n", t)
if not m:
    print("MISS 速览8"); raise SystemExit(1)
new8 = ("8. **\u4e2d\u529e\u3001\u56fd\u529e\u5370\u53d1\u57fa\u7840\u6559\u80b2\u9ad8\u8d28\u91cf\u53d1\u5c55\u610f\u89c1\uff0c\u90e8\u7f725\u4e2a\u65b9\u976217\u9879\u4efb\u52a1\u3002** "
        "\u52302030\u5e74\u514d\u8d39\u6559\u80b2\u8303\u56f4\u7a33\u6b65\u6269\u5927\uff0c\u63a2\u7d22\u5ef6\u957f\u4e49\u52a1\u6559\u80b2\u5e74\u9650\u3002"
        "\uff08[\u4eba\u6c11\u65e5\u62a5](https://paper.people.com.cn/rmrb/pc/content/202612/03/content_30194468.html)\uff5c12\u67082\u65e5\uff09\n")
t = t[:m.start()] + new8 + t[m.end():]

# 「中老铁路」挪回第 7 位前？不：直接把原第 8 条（城市治理）保留在正文，速览只换内容。
io.open(p, "w", encoding="utf-8").write(t)
print("OK")
print("速览条数:", len(re.findall(r"^\d+\. \*\*", t, re.M)))