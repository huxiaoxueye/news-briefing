# -*- coding: utf-8 -*-
import io, sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部")
from textmetric import plain_len

P = r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部\05_归档\2026-12\新闻早报_2026-12-11.md"
s = io.open(P, encoding="utf-8").read()

# 1) 立新能源 PDF 日期 12-10 -> 12-11
s = s.replace("https://static.cninfo.com.cn/finalpage/2026-12-10/1225718550.PDF",
              "https://static.cninfo.com.cn/finalpage/2026-12-11/1225718550.PDF")

# 2) 中新网 404 -> 证券时报
s = s.replace("（来源：[中国新闻网](https://www.chinanews.com.cn/gj/2026-12/10/10746604.shtml)｜12月10日）",
              "（来源：[证券时报](https://www.stcn.com/article/detail/4376126.html)｜12月10日）")

# 3) 法治网 SSL -> http
s = s.replace("https://www.legaldaily.com.cn/index/content/2026-12/10/content_9506643.html",
              "http://www.legaldaily.com.cn/index/content/2026-12/10/content_9506643.html")

# 4) 文末唯一链接数
s = s.replace("43条唯一链接均返回 200", "37条唯一链接均返回 200")

# 5) 传闻节加警示
old = "- **路透：DeepSeek寻求约2500亿美元估值，计划明年2月初前提交上市申请**"
idx = s.find(old)
if idx < 0:
    print("MISS 传闻条")
else:
    end = s.find("\n", idx)
    s = s[:end] + "\n\n*本节内容均未经权威渠道证实，仅反映市场流传信息，请勿据此决策。*" + s[end:]

io.open(P, "w", encoding="utf-8").write(s)
print("ok")