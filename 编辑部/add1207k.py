# -*- coding: utf-8 -*-
import io

p = "05_归档/2026-12/新闻晚报_2026-12-07.md"
s = io.open(p, encoding="utf-8").read()

anchor = "## 五、科技创新\n"
i = s.find(anchor)
assert i > 0

item = (
    "- **15家支付机构被暂停新增银行卡收单商户入网，停新期15—30天**："
    "中国银联12月7日回应称，本次系银联排查发现相关机构违规问题后依规采取措施、督促全面整改，"
    "名单含拉卡拉、星驿付、嘉联支付等头部机构。管控仅限新增商户入网环节，"
    "存量商户交易结算与条码支付不受影响，机构须提交整改报告、经核查验收后恢复权限。"
    "（来源：[第一财经·新浪财经](https://wap.cj.sina.cn/pc/7x24/5263890)｜12月7日）\n\n"
)

s = s[:i] + item + s[i:]
io.open(p, "w", encoding="utf-8").write(s)
print("ok", len(s))