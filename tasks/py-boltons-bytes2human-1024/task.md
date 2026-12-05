# `bytes2human` does not roll over at exact powers of 1024

```python
from boltons.strutils import bytes2human
bytes2human(1024)       # '1024B'  expected '1K'
bytes2human(1024 ** 2)  # '1024K'  expected '1M'
```

Values just below a boundary (e.g. 1023) should stay in the smaller unit.
