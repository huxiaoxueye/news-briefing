# -*- coding: utf-8 -*-
import re, io

P = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻早报_2026-12-01.md"
s = io.open(P, encoding="utf-8").read()
lines = s.split("\n")

NV = '- **英伟达联合四家伙伴在以色列部署超20万块GPU，2030年前完成**：11月30日官宣，Crusoe、Highrise AI、Nebius、SDS AI 采购芯片及网络设备与软件，分阶段部署于当地数据中心，采用Blackwell与Rubin GPU。SDS AI 2027年部署30240块Rubin、2029年累计10万块。金额未披露，媒体估200亿至300亿美元。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04DB500)｜发布：12月1日）'

PQ = '- **Anthropic发布格密码理论论文，称尚不构成现实威胁**：11月30日发布系列论文，由未公开的Claude模型辅助发现。核心是一种量子算法，理论上求解部分结构化格问题渐近快于既有方案，但仅适用于远大于现实的密钥规模，对现行规格仍远慢于已有方法。CIRG评估确认属理论进展，攻击最小参数集需量子操作远超2的1000次方。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261201A04KZ900)｜发布：12月1日）'

DL = '- **Anthropic将下一代模型预训练推迟至少六周，CEO呼吁立法限速**：阿莫代伊11月30日发文披露，预训练由原定11月推迟至2027年1月，用于加强模型权重安全与对齐质量，非因安全事件；若1月仍不满意将继续推迟。已调数十人至安全团队、另有超100人待调岗，修复超1.8万个内部安全问题，新模型设14天冷静期。提出五项立法原则含60至90天等待期。（来源：[第一财经](https://www.yicai.com/brief/103461061.html)｜发布：12月1日07:36）'

# 1) 科技创新节：在"应急管理部"条之后追加三条
idx = [i for i, l in enumerate(lines) if l.startswith("- **应急管理部部署低温雨雪冰冻灾害应对")]
assert len(idx) == 1, idx
pos = idx[0] + 1
lines[pos:pos] = ["", NV, "", PQ, "", DL]

# 2) 速览第 8 条替换为英伟达（速览上限 8 条）
LEAD_NV = '8. **英伟达联合四家伙伴在以色列部署超20万块GPU，2030年前投运。** 采用Blackwell与Rubin平台，以色列算力目标约30万块。（[腾讯新闻](https://news.qq.com/rain/a/20261201A04DB500)｜时间：12月1日）'
j = [i for i, l in enumerate(lines) if l.startswith("8. **科技部发布《智能机器人研发伦理指引》")]
assert len(j) == 1, j
lines[j[0]] = LEAD_NV

s2 = "\n".join(lines)

# 3) 文末声明的唯一链接数由脚本统计
urls = re.findall(r"\]\((https?://[^)]+)\)", s2)
uniq = len(set(urls))
s2 = re.sub(r"\d+条唯一链接", "%d条唯一链接" % uniq, s2)

# 4) 声明的追加说明
old_tail = "本简报仅供参考，不构成投资建议。*"
new_tail = ("本期经补充采编，增补科技创新节三条（英伟达以色列算力部署、Anthropic格密码理论论文、Anthropic推迟下一代模型预训练），"
            "均为11月30日当地发布、12月1日见报，仍在窗口内。其中格密码一项，媒体转述多作“破解抗量子加密”，"
            "实物为理论层面的量子算法加速，仅对远超现实规模的密钥成立，本期按原始论文与CIRG评估口径表述，未采夸大说法。"
            "本简报仅供参考，不构成投资建议。*")
assert s2.count(old_tail) == 1
s2 = s2.replace(old_tail, new_tail)

io.open(P, "w", encoding="utf-8").write(s2)

# 校验
print("链接总数", len(urls), "唯一", uniq)
txt = io.open(P, encoding="utf-8").read()
print("节数", len(re.findall(r"^## ", txt, re.M)))
print("正文条数", len(re.findall(r"^- \*\*", txt, re.M)))
print("速览条数", len(re.findall(r"^\d\. \*\*", txt, re.M)))
print("字数", len(re.sub(r"\s", "", txt)))
for kw in ["2026年2026年", "N条唯一链接", "XXX", "{{"]:
    print("占位符", kw, txt.count(kw))