# `interpose()` raises `StopIteration` on an empty sequence

```python
from toolz import interpose
list(interpose("a", []))   # raises StopIteration, expected []
```
