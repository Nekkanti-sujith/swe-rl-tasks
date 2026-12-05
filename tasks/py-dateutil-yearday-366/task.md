# `relativedelta(yearday=366)` resolves to December 30 in leap years

`yearday=n` should land on day n of the year. Day 366 of a leap year lands one day early:

```python
from datetime import date
from dateutil.relativedelta import relativedelta
date(2024, 1, 1) + relativedelta(yearday=366)   # date(2024, 12, 30)  expected date(2024, 12, 31)
```
