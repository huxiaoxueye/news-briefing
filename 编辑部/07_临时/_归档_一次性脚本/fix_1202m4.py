import re
p = "C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-02.md"
s = open(p, encoding='utf-8').read()

# 两条越窗：优必选 Walker S3（11-29 发布）、金力永磁（12-01 披露）——窗口为当日 08:00—12:30，撤除
rm1 = "\n\n- **优必选Walker S3发布，端侧算力2070TOPS较上代提升5至6倍**：11月29日发布，搭载公司称为全球首个人形机器人纯视觉空间智能方案。该机型主打工厂场景任务执行，具体交付数量与客户名单未披露。（来源：[腾讯新闻](https://news.qq.com/rain/a/20261202A077AW00)｜发布：12月2日）"
rm2 = "\n\n- **金力永磁具身机器人电机转子模组获科技公司定点，已进入爬坡上量**：公司在投资者关系活动记录表中披露，该产品加工精度已达微米级，目前已获项目定点并按客户订单爬坡。现有磁体产能4万吨／年，2027年将具备5万吨实际产能，2027年末总产能有望提升至6万吨／年。（来源：[腾讯新闻](https://gu.qq.com/resources/shy/news/detail-v2/index.html?t=1#/index?_tentrees_trans=0&id=SN2026120117462298d3d7e4)｜发布：12月1日）"

for r in (rm1, rm2):
    if r in s:
        s = s.replace(r, "")

urls = sorted(set(re.findall(r"\]\((http[^)]+)\)", s)))
s = re.sub(r"（\d+条唯一链接均返回 200）", "（%d条唯一链接均返回 200）" % len(urls), s)
open(p, 'w', encoding='utf-8').write(s)
print("unique", len(urls))