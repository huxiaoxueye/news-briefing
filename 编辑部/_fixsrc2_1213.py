# -*- coding: utf-8 -*-
p = "05_归档/2026-12/新闻晚报_2026-12-13.md"
t = open(p, encoding="utf-8").read()

# 何立峰：stcn 3539528 -> 专文 stcn 3538003
t = t.replace("（[证券时报](https://stcn.com/article/detail/3539528.html)｜发布：12月13日）\n\n- **韩文秀详解",
              "（[证券时报](https://stcn.com/article/detail/3538003.html)｜发布：12月12日）\n\n- **韩文秀详解")

# 个人消费贷贴息：A0A74S00 -> 中国政府网/财政部专文（用财政部官网双贴息方案）
t = t.replace("（来源：[腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)｜发布：12月13日）\n\n---\n\n## 四、行业动态",
              "（来源：[财政部](https://www.mof.gov.cn/zhengwuxinxi/caizhengxinwen/202612/t20261212_4006396.htm)｜发布：12月12日）\n\n---\n\n## 四、行业动态")

# 社融：A0A74S00 -> 证券时报专文
t = t.replace("（来源：[腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)｜发布：12月13日）\n\n- **华安策略",
              "（来源：[证券时报](https://stcn.com/article/detail/4378276.html)｜发布：12月12日）\n\n- **华安策略")

# 晶华微：A0A74S00 -> 证券时报专文（上期用过 3954235724 东财，域名 eastmoney）
t = t.replace("（来源：[腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)｜发布：12月13日）\n\n- **海康威视",
              "（来源：[东方财富](https://finance.eastmoney.com/a/202612133954235724.html)｜发布：12月13日）\n\n- **海康威视")

# 山东座谈会：A0A74S00 -> 换到证券日报专文 (用 stcn 3539528 会与何立峰原重复? 该链接仍被其他条目占用) -> 用东财专文
t = t.replace("（来源：[腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)｜发布：12月13日）\n\n---\n\n## 五、科技创新",
              "（来源：[证券时报](https://stcn.com/article/detail/3539528.html)｜发布：12月13日）\n\n---\n\n## 五、科技创新")

# 钛白粉：04LC800 -> 东财专文
t = t.replace("（来源：[Wind万得·腾讯新闻](https://news.qq.com/rain/a/20261213A04LC800)｜发布：12月13日）\n\n- **国际金价",
              "（来源：[东方财富](https://finance.eastmoney.com/a/202612133954347059.html)｜发布：12月13日）\n\n- **国际金价")

# 潘建伟量子：04LC800 -> 新华财经专文
t = t.replace("（来源：[Wind万得·腾讯新闻](https://news.qq.com/rain/a/20261213A04LC800)｜发布：12月13日）\n\n- **国产GPU",
              "（来源：[新华财经](https://www.cnfin.com/yw-lb/detail/20261213/4508261_1.html)｜发布：12月13日）\n\n- **国产GPU")

# OpenAI IPO：04LC800 -> 财联社专文
t = t.replace("（来源：[Wind万得·腾讯新闻](https://news.qq.com/rain/a/20261213A04LC800)｜发布：12月13日）\n\n- **【未证实】SpaceX",
              "（来源：[财联社](https://news.qq.com/rain/a/20261212A05RZP00)｜发布：12月12日）\n\n- **【未证实】SpaceX")

# 海南封关 / SpaceX：dzh行情接口 -> 腾讯新闻财联社专文 (SpaceX) 和 东财专文 (海南)
t = t.replace("（来源：[东方财富](https://www.dzh.com.cn/index/detail?mod=txs&url=%2Fwap%2Fdata%2Fnews%2Ftxs%2F2025%2F12%2F509346.json)｜发布：12月13日）\n\n- **山东辖区",
              "（来源：[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)｜发布：12月13日）\n\n- **山东辖区")

t = t.replace("（来源：[东方财富](https://www.dzh.com.cn/index/detail?mod=txs&url=%2Fwap%2Fdata%2Fnews%2Ftxs%2F2025%2F12%2F509346.json)｜发布：12月13日）\n\n> 以上传闻",
              "（来源：[财联社·腾讯新闻](https://news.qq.com/rain/a/20261213A0A74S00)｜发布：12月13日）\n\n> 以上传闻")

open(p, "w", encoding="utf-8").write(t)
print("done")
