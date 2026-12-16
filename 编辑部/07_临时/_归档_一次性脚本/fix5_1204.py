# -*- coding: utf-8 -*-
import io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

P = r"05_归档/2026-12/新闻早报_2026-12-04.md"
lines = open(P, encoding='utf-8').read().split('\n')

NEW = {}
NEW[37] = '''- **8000亿元3个月期买断式逆回购今日落地，净投放3000亿元、期限跨元旦春节**：央行12月3日公告，12月4日开展8000亿元买断式逆回购，期限91天、到期日2027年3月5日；本月同期限到期5000亿元，故净投放3000亿元。东方金诚王青认为，近期信用债风险事件引发市场波动，加量投放有助稳预期；董希淼称该期限覆盖跨年备付、春节支取与政府债发行扰动。（来源：[证券日报·腾讯新闻](https://news.qq.com/rain/a/20261204A01VXU00)｜发布：12月3日）'''
NEW[41] = '''- **国铁集团客运价格规则2026年12月28日施行，动车组商务座起码计价里程定为100公里**：新版《铁路客运价格规则》自2026年12月28日起施行，替代已施行29年的旧规。新规单设“定价权限”一章：普速列车硬席票价、行李运价执行政府定价，动车组、普速软席、旅游列车票价及杂费实行市场调节价。起码计价里程方面，动车组二等座等为20公里，商务座100公里，卧铺400公里。（来源：[扬子晚报](https://epaper.yzwb.net/pc/con/202612/04/content_1611843.html)｜见报：12月4日）'''
NEW[59] = '''- **阿里云发布Qwen4-max、升级AgentCore，提出AI Coding四段框架**：12月2日至3日在上海“码上2027”大会上，阿里云发布Qwen4-max模型，升级企业级Agent平台AgentCore。官方称Qwen4-max具备高效推理、代码生成与工具编排能力；AgentCore提供沙箱、记忆管理与编排治理。刘伟光提出“模型＋工程化＋基础设施＋转型”框架。（来源：[光明网](https://economy.gmw.cn/2026-12/03/content_39137866.htm)｜12月3日）'''
NEW[61] = '''- **智元开源机器人记忆框架LIFE，一次探索可转复用工具**：12月3日开源的LIFE面向机器人长期在岗后的经验积累，含可塑性记忆与EDM机制。团队称在SSS-Bench上以RoboBeats-2B决策采样替代均匀采样，准确率由46.5%升至60.5%；FindingDory任务加入EDM后成功率由37.5%升至65.8%。（来源：[腾讯新闻·AI前线](https://news.qq.com/rain/a/20261203A0DOC500)｜12月3日）'''

def cnt(it):
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)[^）)]*[）)]", "", it)
    plain = re.sub(r"[（(]\s*\[[^\]]*\]\([^)]*\)\s*[）)]", "", plain)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"\*\*|__|[*`>]", "", plain)
    return len(re.sub(r"\s", "", plain))

for n, txt in NEW.items():
    lines[n - 1] = txt
    print(n, cnt(txt))

open(P, 'w', encoding='utf-8').write('\n'.join(lines))
print("done")