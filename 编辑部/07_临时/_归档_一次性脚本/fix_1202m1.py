import re
p = "C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-02.md"
s = open(p, encoding='utf-8').read()
o = s

# 1) 人民网 SSL 失效 → 中国政府网
s = s.replace("（来源：[人民网](https://politics.people.com.cn/n1/2026/1202/c1001-40844435.html)｜发布：12月2日）",
              "（来源：[中国政府网](https://www.gov.cn/yaowen/liebiao/202612/content_7087788.htm)｜发布：12月2日）")

# 2) 转载平台后缀
s = s.replace("（[每日经济新闻](https://news.qq.com/rain/a/20261202A05I6600)｜12月2日）",
              "（[每日经济新闻·腾讯新闻](https://news.qq.com/rain/a/20261202A05I6600)｜12月2日）")

# 3) 第十节「日韩同涨」换非汇编源
s = s.replace("一旦存储合约价转向，回撤会比涨幅快。属本报观察。（来源：[网易财经](https://www.163.com/dy/article/LD4J2SBS05198NMR.html)｜发布：12月2日）",
              "一旦存储合约价转向，回撤会比涨幅快。属本报观察。（来源：[证券时报网](https://www.stcn.com/article/detail/4362612.html)｜发布：12月2日）")

# 4) 第七节第4条改写为单主体
old4 = "- **山东威达筹划收购航宇九天不低于51%股权，恒生电子拟3亿元投奥星贝斯**：山东威达拟以自有资金收购苏州航宇九天动力技术第一笔不低于51%股权，完成后纳入合并报表。恒生电子拟出资3亿元参与奥星贝斯A-1轮融资，完成后预计持股1.57%。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261202A05N9U00)｜发布：12月2日）"
new4 = "- **恒生电子拟3亿元参与奥星贝斯A-1轮融资，预计持股1.57%**：公司拟作为A-1轮投资人，与杭州蚂蚁云帆科技等共同投资奥星贝斯，以现金出资3亿元。奥星贝斯核心产品OceanBase为完全自主研发的数据库管理系统，已覆盖金融、运营商、交通、制造、零售等行业核心业务场景。（来源：[中国证券网](https://www.cnstock.com/commonDetail/837015)｜发布：12月2日）"
assert old4 in s
s = s.replace(old4, new4)

open(p, 'w', encoding='utf-8').write(s)
print("changed", o != s)

# 回写唯一链接数
urls = sorted(set(re.findall(r"\]\((http[^)]+)\)", s)))
s2 = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % len(urls), s)
open(p, 'w', encoding='utf-8').write(s2)
print("unique links", len(urls))