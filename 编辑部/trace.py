# -*- coding: utf-8 -*-
"""
编辑部留痕自动生成  trace.py  v1.0
==================================
解决什么问题
------------
《章程》2.2.2 要求"必采九类逐项留痕"、2.2.3 要求"科技三线逐条留痕"，
但载体是《选题决策单》这类手填 Markdown 表格。2026-11-24 全面总结实测：
五份模板零填写记录——制度写着要留痕，实际一份都没留。

根因不是编辑不负责，是**留痕成本太高且无回收机制**。凡"结构化记录"
都可以从成稿反推，不该让人手填。

本脚本从成稿里自动抽取，生成一份留痕单，随成稿归档。
人工只做一件事：确认脚本判对了没有（一分钟内）。

用法
----
python trace.py <成稿绝对路径>
python trace.py <成稿绝对路径> --write     # 同时写入 07_临时/留痕_*.md
"""
import os
import re
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- 必采九类：关键词表（《章程》2.2.2） ----------
MUST_NINE = [
    ("① 国家重大决策与政策", ["国务院", "中共中央", "政治局", "全国人大", "发改委", "人民银行", "央行",
                              "财政部", "证监会", "金融监管总局", "工信部", "商务部", "部委", "印发",
                              "通知", "办法", "条例", "规划", "意见", "降准", "降息", "LPR", "MLF"]),
    ("② 国家重大项目", ["核准", "开工", "投产", "并网", "通车", "开通", "通航", "验收", "中标",
                         "全线贯通", "首台", "首套", "建成投运", "机组"]),
    ("③ 国内重要新闻", ["会议", "改革", "试点", "区域战略", "自贸区", "制度安排", "部署", "座谈"]),
    ("④ 经济运行数据", ["GDP", "CPI", "PPI", "PMI", "规上工业", "社零", "社会消费品零售", "固投",
                         "固定资产投资", "进出口", "社融", "信贷", "M1", "M2", "M0", "外储",
                         "财政收支", "失业率", "发电量", "增加值"]),
    ("⑤ 行业数据", ["产销", "开工率", "产能利用率", "库存", "价格指数", "渗透率", "订单", "装车量",
                     "出货量", "排产"]),
    ("⑥ 重要原材料与产品价格", ["原油", "天然气", "煤炭", "铁矿石", "铜", "铝", "锂", "镍", "稀土",
                                 "钢材", "水泥", "玻璃", "生猪", "粮油", "光伏组件", "锂电材料",
                                 "存储芯片", "面板", "化工品", "碳酸锂", "钴", "金价", "油价"]),
    ("⑦ 科技重大突破与创新成果", ["攻关", "首台首套", "获批", "流片", "量产", "大模型", "发布",
                                   "航天", "深海", "国际标准", "专利", "创新药", "器械", "GLM",
                                   "芯片", "架构"]),
    ("⑧ 重要公司动态", ["公告", "业绩预告", "年报", "季报", "重大合同", "并购", "重组", "控制权",
                         "回购", "增持", "分红", "停牌", "复牌", "退市", "减持", "诉讼", "处罚",
                         "立案", "问询", "监管函", "提价", "降价", "扩产", "检修", "拟收购", "要约"]),
    ("⑨ 涉市场重要影响的传闻与澄清", ["传闻", "澄清", "辟谣", "回应", "未证实", "机构观点",
                                       "据报", "知情人士", "市场消息"]),
]

# ---------- 科技三线：实体词表（《章程》2.2.3） ----------
LINE_A = ["大模型", "LLM", "GPT", "Claude", "Gemini", "GLM", "Qwen", "通义", "文心", "豆包",
          "DeepSeek", "Kimi", "月之暗面", "智谱", "OpenAI", "Anthropic", "DeepMind",
          "算力", "训练芯片", "推理芯片", "HBM", "Agent", "开源", "微调", "推理成本",
          "Hugging Face", "arXiv", "英伟达", "NVIDIA", "GPU", "CUDA"]
LINE_B = ["人形机器人", "四足", "机器狗", "AMR", "灵巧手", "关节", "谐波减速器", "丝杠",
          "VLA", "机器人基础模型", "遥操作", "宇树", "智元", "优必选", "傅利叶", "银河通用",
          "本体", "具身", "机器人"]
LINE_C = ["世界模型", "仿真", "合成数据", "自动驾驶", "智驾", "NOA", "城市领航", "激光雷达",
          "工业视觉", "质检", "无人机", "低空", "eVTOL", "适航", "功能安全", "实时性",
          "边缘算力", "Cosmos", "Isaac", "物理引擎"]

SEC_NAMES = ["速览", "国内要闻", "宏观政策", "行业动态", "科技创新", "财经新闻",
             "公司新闻", "市场传闻", "国际新闻", "特别关注"]


def split_sections(text):
    """切成 {节序号: (节名, 正文)}，键 0..9"""
    marks = []
    for m in re.finditer(r"^##\s*([一二三四五六七八九十])、\s*(.+?)\s*$", text, re.M):
        marks.append((m.group(1), m.group(2).strip(), m.start(), m.end()))
    out = {}
    for i, (num, name, s, e) in enumerate(marks):
        end = marks[i + 1][2] if i + 1 < len(marks) else len(text)
        out[i] = (name, text[e:end])
    return out


def items_of(body):
    """取一节的条目（以 - / * / 数字 开头且长度>10 的行），并合并其续行"""
    lines = body.split("\n")
    items, cur = [], None
    for ln in lines:
        if re.match(r"^\s*(?:\d+[\.、]|[-*])\s+\S", ln):
            if cur:
                items.append(cur)
            cur = ln.strip()
        elif cur is not None and ln.strip() and not ln.strip().startswith("#"):
            cur += " " + ln.strip()
        elif not ln.strip() and cur:
            items.append(cur)
            cur = None
    if cur:
        items.append(cur)
    return [x for x in items if len(x) > 10]


def hit_keywords(text, kws):
    return [k for k in kws if k in text]


# ---------- 词形负向表（v1.1，2026-11-28 自检整改措施 24） ----------
# 动机：留痕单只输出"命中 N 次 + 命中哪些词"，人看到的是一句"✅ 有内容 2 次"，
# 就勾了"无误判"。但 11-28 早报的 2 次是假的——「开工」来自"开工率处于低位"
# （属第⑤类行业数据）、「中标」两次来自同一条公司合同公告（属第⑧类公司动态）。
# 机器把一个错误的肯定信号递给人工，人只会顺着它点头。
# 故：命中必须带上下文，且已知词形冲突当场剔除并留痕，不静默吞掉。
NEG_CTX = {
    # 词：不该算作本类的上下文特征（出现即判为词形冲突）
    "开工": ["开工率"],
    "通车": [],          # 通车本身无冲突；另见词表补"开通"
    "中标": [],          # 中标须靠结构判据（见 PROJECT_HINT），此处不按词形剔除
}

# 结构判据：②类要「项目级」中标，债券／央票／逆回购的"中标利率"不属重大项目。
# 判据落在"中标"后紧跟的金额单位与"利率/招标/期"等词，不落在"中标"本身。
BOND_HINT = ["中标利率", "中标总量", "多重价位中标", "价格中标", "中标收益率"]

# ---------- 境外判定（v1.2，2026-11-28 自检整改措施 24 续） ----------
# 动机：11-28 早报④类"经济运行数据"10 次命中里，3 次是法国 CPI、欧元区 CPI 预期、
# 日本东京核心 CPI。章程 2.2.2 第 4 类的必采范围明写"统计局、央行、海关总署、财政部
# 等发布的"，指国内数据。境外通胀进的是「国际新闻」节，不该让④类显得"已扫掠"。
#
# 判据只看「关键词紧邻前缀 + 关键词」这十几字，不看整段上下文：
# 首版按 ±26 字窗口找国名，19 期实测误杀 3 处——「工信部与8个试点省市在上海启动
# 全球6G大会」因含"全球"被剔、「金科股份被证监会立案」因引用来源含"东京"被剔、
# 「商务部就欧盟措施答记者问」因后文含"欧盟"被剔。这三处国名都不修饰关键词本身。
#
# 注意：表里只写地域词，不写"欧洲央行"这种带实体后缀的完整词。
# 因为匹配对象是 pre + kw（前缀末尾最多 10 字 + 关键词），拆开才能对上。
FOREIGN_CTX = ["欧洲", "欧元区", "欧盟", "日本", "东京", "法国", "德国", "西班牙",
               "意大利", "英国", "美国", "美联储", "韩国", "印度", "巴西", "俄罗斯",
               "加拿大", "澳大利亚", "东南亚", "越南", "墨西哥"]

# 哪些类别要求"境内"。①类不要求——国务院、发改委等词天然指境内，
# 但"央行"会命中"欧洲央行"，故①类也须判境外。
DOMESTIC_ONLY = {"① 国家重大决策与政策", "③ 国内重要新闻", "④ 经济运行数据"}


def hits_with_ctx(text, kws, width=26):
    """返回 [(词, 上下文, 前缀)]，让留痕单能显示"这个词出现在哪"。

    只看词表命中的结果是不可核对的：同一个「开工」既可能是重大项目开工，
    也可能是"开工率"这种行业数据。给出上下文，人才能在 3 秒内判断真伪。

    「前缀」= 关键词之前紧邻的 10 字，专供境外判定用。为什么不看整段上下文：
    首版按 ±26 字窗口找国名，19 期实测误杀 3 处——「工信部与8个试点省市
    在上海启动全球6G大会」因含"全球"被剔、「金科股份被证监会立案」因引用
    来源含"东京"被剔、「商务部就欧盟措施答记者问」因后文含"欧盟"被剔。
    这三处的国名都不修饰关键词本身。故只取前缀：欧洲央行、日本央行、
    法国CPI 这类复合词里，国名必定紧贴关键词之前。
    """
    out = []
    for k in kws:
        for m in re.finditer(re.escape(k), text):
            s = max(0, m.start() - width)
            e = min(len(text), m.end() + width)
            ctx = re.sub(r"\s+", " ", text[s:e]).strip()
            pre = text[max(0, m.start() - 10):m.start()]
            out.append((k, ctx, pre))
    return out


def judge_hit(kw, ctx, label=None, pre=""):
    """判一次命中是真是假。返回 (是否保留, 理由)。

    保守原则：只有能明确判定为词形冲突或非项目级的才剔除，
    判不准的一律保留并标"待人工判断"——宁可多给人看，不可替人做假决定。
    """
    # ① 词形冲突：如「开工」落在"开工率"里
    for bad in NEG_CTX.get(kw, []):
        if bad in ctx:
            return False, f"词形冲突（{bad}）"
    # ② 债券／货币市场操作：中标利率、中标总量等，非项目中标
    if kw == "中标":
        for bad in BOND_HINT:
            if bad in ctx:
                return False, "非项目级（债券／回购招标）"
    # ③ 境外事项：①③④类要求境内。只看「前缀+关键词」这一小段，不看整段上下文
    #   （整段窗口会把"商务部就欧盟措施答记者问"这类中方回应误杀）。
    if label in DOMESTIC_ONLY:
        tight = pre + kw
        for bad in FOREIGN_CTX:
            if bad in tight:
                return False, f"境外事项（{bad}）"
    return True, ""


def analyze(path):
    text = open(path, encoding="utf-8").read()
    base = os.path.basename(path)
    m = re.match(r"新闻(早|午|晚)报_(\d{4}-\d{2}-\d{2})", base)
    kind = m.group(1) if m else "?"
    date = m.group(2) if m else "?"

    secs = split_sections(text)
    sec_count = {}
    for i, (name, body) in secs.items():
        sec_count[name] = len(items_of(body))

    # 正文（去掉速览节，速览是索引，重复计会虚高）
    body_text = "\n".join(b for i, (n, b) in secs.items() if i != 0)

    # 必采九类（v1.1：命中带上下文 + 已知词形冲突当场剔除）
    # 结构：(类别, 有效命中数, [(词, 上下文)], [(词, 上下文, 剔除理由)])
    nine = []
    nine_ctx = {}
    for label, kws in MUST_NINE:
        keeps, drops = [], []
        for kw, ctx, pre in hits_with_ctx(body_text, kws):
            ok, why = judge_hit(kw, ctx, label, pre)
            (keeps if ok else drops).append((kw, ctx) if ok else (kw, ctx, why))
        # 同一词多次命中在"词次"里各算一次，与原口径一致（正文命中词次）
        words = []
        for kw, _ in keeps:
            if kw not in words:
                words.append(kw)
        nine.append((label, len(keeps), words[:6], drops))
        # 上下文按类别存一份，供渲染时逐处摊开（v1.1）
        # 每类最多留 8 处，避免留痕单被某类刷屏
        nine_ctx[label] = keeps[:8]

    # 科技三线（在同一份正文里判，归线取命中最多的一条为主，其余作交叉）
    a = hit_keywords(body_text, LINE_A)
    b = hit_keywords(body_text, LINE_B)
    c = hit_keywords(body_text, LINE_C)
    lines = [("A线 AI", a), ("B线 具身智能", b), ("C线 物理AI", c)]

    # 来源与链接（口径与 selfcheck.py 一致：文件头「来源：」计数）
    src = len(re.findall(r"来源[：:]", text))
    links = re.findall(r"\]\((https?://[^)]+)\)", text)
    uniq = sorted(set(links))

    # 篇幅
    body_items = []
    for i, (n, bd) in secs.items():
        if i == 0:
            continue
        body_items += items_of(bd)
    lens = []
    for it in body_items:
        s = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
        s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
        s = re.sub(r"\*\*|__|\*", "", s)
        lens.append(len(re.sub(r"\s", "", s)))

    return dict(base=base, kind=kind, date=date, secs=secs, sec_count=sec_count,
                nine=nine, nine_ctx=nine_ctx, lines=lines, src=src, links=links, uniq=uniq,
                body_n=len(body_items), lens=lens,
                words=len(re.findall(r"[\u4e00-\u9fff]", text)))


def render(d):
    L = []
    L.append(f"# 留痕单 · {d['date']} 新闻{d['kind']}报")
    L.append("")
    L.append(f"> 自动生成于 {datetime.now():%Y-%m-%d %H:%M:%S}　｜　工具：`trace.py v1.0`")
    L.append("> **用途**：替代手填《选题决策单》，把「必采九类」「科技三线」留痕从填空题变成校对题。")
    L.append("> **人工只需做一件事**：通读下方判定，确认没有明显误判，在末行勾选。")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 一、本期基本盘")
    L.append("")
    L.append("| 项目 | 数值 |")
    L.append("|---|---|")
    L.append(f"| 刊次 | 新闻{d['kind']}报 {d['date']} |")
    L.append(f"| 全文字数 | {d['words']:,} |")
    L.append(f"| 节数 | {len(d['secs'])} / 10 |")
    L.append(f"| 正文章节条目 | {d['body_n']} 条 |")
    L.append(f"| 速览条目 | {len(items_of(d['secs'][0][1])) if 0 in d['secs'] else '—'} 条 |")
    L.append(f"| 来源标注 | {d['src']} 处 |")
    L.append(f"| 链接 / 唯一 | {len(d['links'])} / {len(d['uniq'])} |")
    if d["lens"]:
        L.append(f"| 正文篇幅 | 均 {sum(d['lens'])//len(d['lens'])} 字，最长 {max(d['lens'])} 字 |")
    L.append("")
    L.append("### 各节条数")
    L.append("")
    L.append("| 节 | 条数 |")
    L.append("|---|---|")
    for i, name in enumerate(SEC_NAMES):
        # 节名匹配：成稿里第一节写作「早报速览／午报速览／晚报速览」，
        # 故用「包含」双向匹配；先按序位精确取，再回落包含匹配
        got = None
        if i in d["secs"]:
            got = len(items_of(d["secs"][i][1]))
        else:
            for real, n in d["sec_count"].items():
                if name in real or real in name:
                    got = n
                    break
        L.append(f"| {name} | {got if got is not None else '—'} |")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 二、必采九类扫掠留痕（《章程》2.2.2）")
    L.append("")
    L.append("> **扫掠义务非见报义务**：命中 0 条不等于漏采——窗口内确无发生即为正常。")
    L.append("> 本表只回答一个问题：**这九类我们都过了一遍吗？**")
    L.append(">")
    L.append("> ⚠ **2026-11-30 教训**：本表统计的是「关键词被触发次数」，**不是**「大事有没有进稿」。")
    L.append("> 当日晚报此处显示「命中 9/9 类」、九行全 ✅，据此签字；实际漏采 9 条，")
    L.append("> 含金正恩访华（①类）、杜特尔特海牙受审（③类）两条头条——两条都被同类的")
    L.append("> 31 处、7 处同词命中「平均」掉了。**命中 9/9 只证明词表被触发，不证明该采的采到了。**")
    L.append("> 故下表只作线索，签发前必须另做一次「必采清单逐条见报核对」，见第四段。")
    L.append("")
    L.append("| # | 类别 | 有效命中 | 判定 | 命中关键词 | 剔除 |")
    L.append("|---|---|---|---|---|---|")
    hit_n = 0
    for label, n, kws, drops in d["nine"]:
        verdict = "✅ 有内容" if n > 0 else "— 窗口内无发生／待确认"
        if n > 0:
            hit_n += 1
        dcell = f"{len(drops)} 处" if drops else "—"
        L.append(f"| | {label} | {n} | {verdict} | {'、'.join(kws) if kws else '—'} | {dcell} |")
    L.append("")
    L.append(f"**命中 {hit_n}/9 类。**")
    if hit_n < 5:
        L.append("")
        L.append(f"> ⚠ 仅命中 {hit_n} 类，低于常态。请确认：是窗口内确实清淡，还是扫掠不到位？"
                 "若为后者，按漏采记三级差错。")

    # v1.1：把每一处命中的上下文摊开给人工看。
    # 只用数字下结论是危险的——11-28 早报②类显示"2 次"，两次全是假的，
    # 而真正的三条高铁开通反而漏了。数字给了肯定信号，人就不会再去看原文。
    any_hits = any(k for _, _, k, _ in d["nine"])
    if any_hits:
        L.append("")
        L.append("### 命中上下文（逐处核对，判断是否真属本类）")
        L.append("")
        for label, n, kws, drops in d["nine"]:
            if n == 0:
                continue
            L.append(f"**{label}**")
            L.append("")
            for kw in kws:
                for kw2, ctx in [(a, b) for a, b in d.get("nine_ctx", {}).get(label, [])
                                 if a == kw]:
                    L.append(f"- `{kw}` …{ctx}…")
            L.append("")
    if any(drops for _, _, _, drops in d["nine"]):
        L.append("### 已自动剔除的命中（词形冲突／非项目级，不计入有效命中）")
        L.append("")
        for label, n, kws, drops in d["nine"]:
            for kw, ctx, why in drops:
                L.append(f"- `{kw}`（{why}）…{ctx}…")
        L.append("")
        L.append("> 剔除只是不计数，**不代表原文没有问题**。若某处剔除判断有误，"
                 "请在第四段勾选时说明。")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 三、科技三线扫掠留痕（《章程》2.2.3）")
    L.append("")
    L.append("> **归线顺序**：有本体且强调身体学习→B；无本体但作用于物理世界→C；纯数字→A。")
    L.append("> 同一事件只归一条主线，另一线最多加一句交叉指引。本表只做关键词定位，**归线由人最终确认**。")
    L.append("")
    L.append("| 线 | 正文命中词次 | 判定 | 命中实体 |")
    L.append("|---|---|---|---|")
    for label, kws in d["lines"]:
        verdict = "✅ 有内容" if kws else "— 本期无"
        L.append(f"| {label} | {len(kws)} | {verdict} | {'、'.join(kws[:8]) if kws else '—'} |")
    L.append("")
    L.append("**证据级别自检**（《章程》2.2.3 四级，三条禁止写法按二级差错认定）：")
    L.append("")
    L.append("- [ ] 没有把**演示／发布会**写成已量产")
    L.append("- [ ] 没有把**单一场景成功率**写成通用能力")
    L.append("- [ ] 没有把**厂商时间表**写成确定节点")
    L.append("- [ ] 厂商参数均冠「公司称／官方称」")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## 四、人工确认")
    L.append("")
    L.append("### 4.1 必采清单逐条见报核对（2026-11-30 新增，硬要求）")
    L.append("")
    L.append("> 上表「命中 N/9 类」**不能代替**这一步。做法：动笔前从当日窗口内列出")
    L.append("> 必采清单（头条级＋九类各选重大项），签发前逐条回稿里找对应条目，")
    L.append("> **找不到就是漏采**，不因同类别别处有命中而放过。")
    L.append("")
    L.append("| 项 | 填写 |")
    L.append("|---|---|")
    L.append("| 本窗口必采清单共 n 条 | ____ 条 |")
    L.append("| 稿中已见报 n 条 | ____ 条 |")
    L.append("| 未进稿的条目及理由 | ____（无则写「无」） |")
    L.append("")
    L.append("**两个数字不等即为漏采，须先补稿或写明不采理由，再签发。**")
    L.append("")
    L.append("### 4.2 三项判定")
    L.append("")
    L.append("| 项目 | 结论 |")
    L.append("|---|---|")
    L.append("| 必采九类判定是否有误判 | ☐ 无　☐ 有（说明：______） |")
    L.append("| 科技三线归线是否正确 | ☐ 正确　☐ 需调整（说明：______） |")
    L.append("| 4.1 清单是否逐条核过 | ☐ 已核（n 条见报 n 条）　☐ 未核（不得签发） |")
    L.append("")
    L.append("> 确认栏只需勾选，不需重写内容。**脚本做九成，人做最后一成判断。**")
    L.append("")
    return "\n".join(L)


def fingerprint(text):
    """留痕单的「内容指纹」：正文章节条目数 + 唯一链接数。

    为什么需要指纹（2026-12-01 教训）：
        人工确认是"对某一版内容"的确认，不是对"这份稿"的永久背书。
        12-01 晚报跑了 6 轮 --stage，每轮 `--write` 整份重写，
        第四段勾选每轮被清空，于是每轮都要另跑一个 tick 脚本补勾。
        tick 脚本靠人记得跑——那就是把机械劳动又还给了人。
        但反过来，无条件保留勾选更糟：11-30 正是"九类全勾、实际漏采 9 条"，
        勾选必须跟着内容走——内容一改，上一版的确认就不再指向这一版。

    故：条目数与唯一链接数都不变（纯重渲染）→ 保留人工确认；
        任一变化（增删了条目）→ 确认作废，4.1 两数退回空白，强制重核。
    """
    m1 = re.search(r"正文章节条目\s*\|\s*(\d+)", text)
    m2 = re.search(r"链接 / 唯一\s*\|\s*\d+\s*/\s*(\d+)", text)
    return (m1.group(1) if m1 else "?", m2.group(1) if m2 else "?")


def carry_over(new_text, old_path):
    """把上一版留痕单的人工确认搬到新生成的文本上。返回 (文本, 说明)。

    说明为 None 表示已原样沿用；为字符串时是"作废理由"（须打印告警）。
    """
    if not os.path.isfile(old_path):
        return new_text, "首版（无上一版可沿用）"
    try:
        old = open(old_path, encoding="utf-8").read()
    except Exception as e:
        return new_text, f"上一版不可读（{e}）"
    fo, fn_ = fingerprint(old), fingerprint(new_text)
    if fo != fn_:
        return new_text, (f"内容已变：正文条目 {fo[0]}→{fn_[0]}、唯一链接 {fo[1]}→{fn_[1]}，"
                          f"上一版人工确认作废，4.1 两数须重新核对")

    # 1) 第三段的证据级别自检勾选框（按行文本匹配，避免顺序错位）
    states = {m.group(2).strip(): m.group(1)
              for m in re.finditer(r"^- \[([xX ])\] (.+?)\s*$", old, flags=re.M)}
    for body, st in states.items():
        if st.strip().lower() != "x":
            continue
        new_text = re.sub(r"^- \[ \] " + re.escape(body) + r"\s*$",
                          f"- [x] {body}", new_text, flags=re.M)

    # 2) 第四段整段沿用
    tail_new = re.search(r"##\s*四、人工确认.*", new_text, flags=re.S)
    tail_old = re.search(r"##\s*四、人工确认.*", old, flags=re.S)
    if tail_new and tail_old:
        carried = tail_old.group(0).rstrip() + \
            "\n\n> ⓘ 本段沿用上一版人工确认（内容指纹未变：条目 {} 条／唯一链接 {} 条，仅重新渲染）。\n".format(*fn_)
        new_text = new_text[:tail_new.start()] + carried
    return new_text, None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    if not os.path.exists(path):
        print(f"找不到稿件：{path}")
        return 2
    d = analyze(path)
    out = render(d)
    if "--write" in sys.argv:
        os.makedirs(os.path.join(HERE, "07_临时"), exist_ok=True)
        fn = os.path.join(HERE, "07_临时", f"留痕_{d['date']}_新闻{d['kind']}报.md")
        out, note = carry_over(out, fn)
        print(out)
        open(fn, "w", encoding="utf-8").write(out)
        print(f"\n[已写入] {fn}")
        if note is None:
            print("[沿用] 上一版人工确认已保留（内容未变）")
        else:
            print(f"[提示] 未沿用人工确认：{note}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())