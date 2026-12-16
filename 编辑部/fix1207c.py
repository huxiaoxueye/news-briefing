# -*- coding: utf-8 -*-
import io
p = r"C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻晚报_2026-12-07.md"
s = io.open(p, encoding='utf-8').read()
old_sk = "7. **杰普特与北美AI数据通信客户签战略协议，2027年预计采购光连接产品5亿美元。** 同日公告5000万至7000万元回购注销。（[上海证券报](https://www.cnstock.com/commonDetail/839342)｜12月7日）"
new_sk = "7. **杰普特与北美AI数据通信客户签战略协议，2027年预计采购光连接产品5亿美元。** 同日公告5000万至7000万元回购注销。（[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-08/1225711911.PDF)｜12月7日）"
old_corp = "前三季度营收26.3亿元、同比增74%。（来源：[中国证券网](https://www.cnstock.com/commonDetail/839342)｜12月7日）"
new_corp = "前三季度营收26.3亿元、同比增74%。（来源：[巨潮资讯](http://static.cninfo.com.cn/finalpage/2026-12-08/1225711911.PDF)｜12月7日）"
for a, b in [(old_sk, new_sk), (old_corp, new_corp)]:
    if a not in s:
        print("MISS:", a[:40])
    s = s.replace(a, b, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print("done")