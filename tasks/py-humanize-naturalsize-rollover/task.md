# `naturalsize()` shows "1000.0 kB" instead of "1.0 MB" at unit boundaries

The suffix is chosen before rounding, so values just below a boundary render with a mantissa of 1000:

```python
humanize.naturalsize(999999)               # '1000.0 kB'  expected '1.0 MB'
humanize.naturalsize(1024**2 - 1, True)    # '1024.0 KiB' expected '1.0 MiB'
```
