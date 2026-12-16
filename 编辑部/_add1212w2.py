# -*- coding: utf-8 -*-
import io
p = "05_归档/2026-12/新闻晚报_2026-12-12.md"
s = io.open(p, encoding="utf-8").read()

# 1) 国际新闻塞尔维亚首条：补入20:36警方7人死亡的最新升级
old1 = "中国驻塞尔维亚大使馆12日称14名中国公民留院治疗。（来源：[央视新闻](https://ysxw.cctv.cn/article.html?toc_style_id=feeds_default&t=1797073772538&item_id=3998484441474490162&channelId=1215)｜发布：12月12日）"
new1 = "中国驻塞尔维亚大使馆12日称14名中国公民留院治疗。塞警方20时36分通报，事故已造成7人死亡。（来源：[央视新闻](https://ysxw.cctv.cn/article.html?toc_style_id=feeds_default&t=1797073772538&item_id=3998484441474490162&channelId=1215)、[东方财富](https://finance.eastmoney.com/a/202612123954243242.html)｜发布：12月12日）"
assert s.count(old1) == 1, ("首条", s.count(old1))
s = s.replace(old1, new1, 1)

# 2) 速览第4条同步补死亡数（控制在80字硬上限内）
old2 = "塞尔维亚贝尔格莱德军工厂爆炸已致超1000人受伤，14名中国公民留院治疗。** 武装冲突可能性未排除，该市进入紧急状态。"
new2 = "塞尔维亚贝尔格莱德军工厂爆炸已致7人死亡、超1000人受伤，14名中国公民留院治疗。** 该市进入紧急状态。"
assert s.count(old2) == 1, ("速览", s.count(old2))
s = s.replace(old2, new2, 1)

io.open(p, "w", encoding="utf-8").write(s)
print("已补入塞尔维亚7人死亡升级")
