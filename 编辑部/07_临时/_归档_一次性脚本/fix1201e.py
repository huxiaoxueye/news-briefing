# -*- coding: utf-8 -*-
"""速览：CBAM 条下移，换入俄军空袭（国际重大事件进速览，11-30 教训）"""
import io

P = "05_归档/2026-12/新闻晚报_2026-12-01.md"
s = io.open(P, encoding="utf-8").read()

old = ("5. **商务部就欧盟碳边境调节机制及扩围提案对华影响公开征求意见。** "
       "意见期12月1日至31日，为期一个月。"
       "（[腾讯新闻](https://news.qq.com/rain/a/20261201A0CPN100)｜时间：12月1日）")
new = ("5. **俄军对乌发动大规模空袭，基辅5人死亡、数十人受伤。** "
       "泽连斯基称俄方发射40枚导弹及近百架无人机，切尔卡瑟跨河桥梁被击中。"
       "（[腾讯新闻](https://news.qq.com/rain/a/20261201A0E6J200)｜时间：12月1日）")
assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8").write(s)
print("✓ 速览第5条已换为俄军空袭")
for ln in s.split("## 一、晚报速览")[1].split("---")[0].strip().split("\n\n"):
    if ln.strip()[:1] in "12345678":
        print(len(ln.strip()), ln.strip()[:18])