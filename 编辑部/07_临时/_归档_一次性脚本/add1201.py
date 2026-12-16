# -*- coding: utf-8 -*-
import re

def cnt(it):
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))

items = {}

items["nv"] = '- **英伟达联合四家伙伴在以色列部署超20万块GPU，2030年前完成**：11月30日官宣，Crusoe、Highrise AI、Nebius、SDS AI 已采购芯片及配套网络设备与软件，分阶段在当地数据中心部署，采用Blackwell与Rubin GPU、Grace与Vera CPU。Nebius已签约超200兆瓦容量；SDS AI 2027年部署30240块Rubin、2029年累计10万块；Highrise AI与Kardan合作扩容。金额未披露，媒体估200亿至300亿美元。证据级别：厂商已发布并启动建设。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04DB500)｜发布：12月1日）'

items["pq"] = '- **Anthropic发布格密码理论论文，称尚不构成现实威胁**：11月30日发布系列论文，由未公开的Claude模型辅助发现。核心为一种量子算法，理论上求解部分结构化格问题（ML-KEM、ML-DSA所依赖的数学基础）渐近速度快于既有方案，但仅适用于远大于现实的密钥规模，对现行密钥规格仍远慢于已有方法。CIRG初步评估确认属理论密码分析进展，攻击最小参数集ML-KEM-512所需量子操作远超2的1000次方。证据级别：已发布完整论文与证明。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04KZ900)｜发布：12月1日）'

items["delay"] = '- **Anthropic将下一代模型预训练推迟至少六周，CEO呼吁立法限速**：阿莫代伊11月30日发文披露，预训练由原定11月推迟至2027年1月，用于加强模型权重安全与对齐质量，并非因安全事件；若1月仍不满意将继续推迟。已调数十人至安全对齐团队，另有超100人待调岗，内部发现并修复超1.8万个安全问题，新模型设14天冷静期。提出五项立法原则，含60至90天等待期。证据级别：公司公开披露。（来源：[第一财经](https://www.yicai.com/brief/103461061.html)｜发布：12月1日07:36）'

items["lead"] = '7. **英伟达联合四家伙伴在以色列部署超20万块GPU，2030年前分阶段投运。** 采用Blackwell与Rubin平台，以色列国家算力目标约30万块。（[腾讯新闻](https://news.qq.com/rain/a/20261201A04DB500)｜时间：12月1日）'

for k, v in items.items():
    print(k, cnt(v))