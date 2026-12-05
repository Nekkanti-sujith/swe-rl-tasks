# `TLRUCache` silently keeps the old value when a key is overwritten with an already-expired value

If the new value's time-to-use is already expired, the assignment is skipped -- but the *previous* value
stays in the cache, so the caller keeps reading stale data:

```python
cache = TLRUCache(maxsize=2, ttu=lambda k, v, t: t + v, timer=my_timer)
cache[1] = 5
cache[1] = 0      # expires immediately
cache.get(1)      # 5 -- expected None; the key should no longer be present
```
