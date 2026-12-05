# `Cache.__setitem__` evicts other items when growing an existing key, even though it fits

When an existing key is assigned a larger value, the cache reserves the *full* new size instead of only
the difference, so it evicts entries unnecessarily:

```python
cache = cachetools.Cache(maxsize=10, getsizeof=lambda x: x)
cache[3] = 3
cache[4] = 4
cache[4] = 7      # total is now 3 + 7 = 10 <= maxsize
3 in cache        # False -- expected True, nothing needed to be evicted
```
