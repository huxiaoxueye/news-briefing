# -*- coding: utf-8 -*-
import io

p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-11/新闻午报_2026-11-30.md"
s = io.open(p, encoding="utf-8").read()

anchor = "- **中国通号（688009.SH）公告"
add = """- **小米集团11月30日披露，前三季度研发投入274亿元、同比增16.5%，第三季度单季92亿元已相当于2020年全年。** 同期发布玄戒O3、O100、D100三款自研芯片，分别定位AI旗舰SoC、高带宽AI加速与智驾算力；开源模型MiMo-V2.6-Pro进入全球开源第一梯队。**本报观察**：人形机器人在汽车工厂完成8小时稳定作业，验证的是产线级连续运行而非单次演示；雷军称未来5年硬核科技投入超2000亿元。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261130A06AS500)｜时间：11月30日）

"""
assert anchor in s, "anchor missing"
assert "274亿元" not in s
s = s.replace(anchor, add + anchor, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("OK, len:", len(s))