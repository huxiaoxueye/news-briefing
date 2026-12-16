import io
p = r'C:/Users/Administrator/WorkBuddy/spaces/2026_11_19_21-09-21/编辑部/05_归档/2026-12/新闻午报_2026-12-01.md'
s = io.open(p, encoding='utf-8').read()
rep = [
 ('[每日经济新闻](https://news.qq.com/rain/a/20261201A05KI400)', '[每日经济新闻·腾讯新闻](https://news.qq.com/rain/a/20261201A05KI400)'),
 ('[每日经济新闻](https://news.qq.com/rain/a/20261201A07HC900)', '[每日经济新闻·腾讯新闻](https://news.qq.com/rain/a/20261201A07HC900)'),
 ('[财联社](https://news.qq.com/rain/a/20261201A05M7U00)', '[财联社·腾讯新闻](https://news.qq.com/rain/a/20261201A05M7U00)'),
 ('[人民网](https://news.qq.com/rain/a/20261201A07A9T00)', '[人民网·腾讯新闻](https://news.qq.com/rain/a/20261201A07A9T00)'),
 ('[央广网](https://news.qq.com/rain/a/20261201A04EXE00)', '[央广网·腾讯新闻](https://news.qq.com/rain/a/20261201A04EXE00)'),
 ('[驱动中国](https://news.qq.com/rain/a/20261201A052XR00)', '[驱动中国·腾讯新闻](https://news.qq.com/rain/a/20261201A052XR00)'),
 ('[经济参考报](https://news.yunnan.cn/system/2026/12/01/034207206.shtml)', '[经济参考报·云南网](https://news.yunnan.cn/system/2026/12/01/034207206.shtml)'),
 ('[华泰证券](https://www.163.com/dy/article/LD21SQDQ05568W0A.html)', '[华泰证券·网易](https://www.163.com/dy/article/LD21SQDQ05568W0A.html)'),
 ('[光大期货](https://finance.sina.com.cn/money/future/fmnews/2026-12-01/doc-inkaqvsk3090076.shtml)', '[光大期货·新浪财经](https://finance.sina.com.cn/money/future/fmnews/2026-12-01/doc-inkaqvsk3090076.shtml)'),
 ('[科创板日报](https://www.cls.cn/telegraph)', '[科创板日报·财联社](https://www.cls.cn/telegraph)'),
 ('[证券时报](https://www.163.com/dy/article/LD2FPHDD053469RG.html)', '[证券时报·网易](https://www.163.com/dy/article/LD2FPHDD053469RG.html)'),
]
for a, b in rep:
    s = s.replace(a, b)
io.open(p, 'w', encoding='utf-8').write(s)
import re
print('unique:', len(set(re.findall(r'\]\((http[^)]*)\)', s))))
print('total:', len(re.findall(r'\]\((http[^)]*)\)', s)))