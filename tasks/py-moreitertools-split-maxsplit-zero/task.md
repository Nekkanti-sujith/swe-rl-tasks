# `split_before` / `split_after` / `split_when` yield `[[]]` for empty input when `maxsplit=0`

With `maxsplit=-1` an empty input produces no chunks, but with `maxsplit=0` it produces one empty chunk:

```python
list(mi.split_before([], lambda x: x, maxsplit=0))   # [[]]  expected []
list(mi.split_after([], lambda x: x, maxsplit=0))    # [[]]  expected []
list(mi.split_when("", lambda a, b: a != b, maxsplit=0))  # [[]]  expected []
```

This should match `str.split` semantics and the `maxsplit=-1` behaviour.
