# Text wrapping hangs forever on wide characters when the width is 1

Wrapping text that contains wide (2-column) characters, such as Korean or Chinese, into a column narrower
than one character never terminates:

```python
from tabulate import _CustomTextWrap as CTW
CTW(width=1).wrap("한글")   # never returns
```

Wrapped lines should also never exceed the requested display width when that is possible.
