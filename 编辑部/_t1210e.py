import io,re
p='05_归档/2026-12/新闻午报_2026-12-10.md'
s=io.open(p,encoding='utf-8').read()
# 东财转载：补平台后缀
s=s.replace('[新华财经](https://finance.eastmoney.com','[新华财经·东方财富](https://finance.eastmoney.com')
s=s.replace('[中证网](https://finance.eastmoney.com','[中国证券报·东方财富](https://finance.eastmoney.com')
s=s.replace('[财联社](https://finance.eastmoney.com','[财联社·东方财富](https://finance.eastmoney.com')
s=s.replace('[21世纪经济报道](https://finance.eastmoney.com','[21世纪经济报道·东方财富](https://finance.eastmoney.com')
io.open(p,'w',encoding='utf-8').write(s)
print(s.count('·东方财富]'))
