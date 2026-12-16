# -*- coding: utf-8 -*-
import io, sys
sys.path.insert(0, r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部")
from textmetric import plain_len

P = r"C:\Users\Administrator\WorkBuddy\spaces\2026_11_19_21-09-21\编辑部\05_归档\2026-12\新闻早报_2026-12-11.md"
lines = io.open(P, encoding="utf-8").read().split("\n")

NEW = {}
NEW['前11个月进出口49.8万亿元'] = '''- **前11个月进出口49.8万亿元、增20.8%，机电产品出口18.74万亿元、增25.9%**：海关总署12月8日数据，出口28.87万亿元增18.1%，进口20.93万亿元增24.6%，进口增速快于出口。11月当月进出口4.99万亿元增27.8%。对东盟8.52万亿元增24.8%，对欧盟5.85万亿元增8.9%。（来源：[央广网](https://www.cnr.cn/newscenter/native/gd/20261210/t20261210_527899233.shtml)｜12月10日）'''

NEW['15只半导体主题ETF单日成交959亿元'] = '''- **15只半导体主题ETF单日成交959亿元，中韩半导体ETF华泰柏瑞成交456亿元创纪录**：12月10日科创成长板块剧烈波动，该ETF换手率424.46%、溢价率8.55%，盘中一度涨超9%、收盘涨2.14%；科创半导体ETF华夏成交265.24亿元，盘中最高涨15.38%、收盘涨2.21%。11月以来半导体主题ETF合计净流入324.5亿元。（来源：[中国证券网](https://www.cnstock.com/commonDetail/840960)｜12月10日）'''

NEW['美国11月CPI同比涨3.7%'] = '''- **美国11月CPI同比涨3.7%、环比降0.1%，核心CPI同比涨2.9%创14个月新高**：美国劳工部12月10日数据，环比降0.1%为6月以来首次转负，主因能源价格指数降4.6%、汽油降8.6%；核心CPI环比涨0.2%、同比涨2.9%，高于9月的2.6%。数据公布后美元指数短线走高，市场押注美联储1月再加息25个基点。（来源：[中国新闻网](https://www.chinanews.com.cn/gj/2026-12/10/10746604.shtml)｜12月10日）'''

done = set()
for i, ln in enumerate(lines):
    for k, v in NEW.items():
        if k in ln and ln.startswith("- **") and k not in done:
            lines[i] = v
            done.add(k)
            break
missing = set(NEW) - done
if missing:
    print("MISS:", missing)
io.open(P, "w", encoding="utf-8").write("\n".join(lines))
for k, v in NEW.items():
    print(plain_len(v), k[:22])