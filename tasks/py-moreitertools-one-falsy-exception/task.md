# `one()` / `only()` ignore a custom exception whose instances are falsy

`more_itertools.one(iterable, too_short=..., too_long=...)` and `more_itertools.only(iterable, too_long=...)`
let callers pass their own exception. If that exception object is *falsy*, it is ignored and a generic
`ValueError` is raised instead.

```python
class FalsyError(Exception):
    def __bool__(self):
        return False

mi.one([], too_short=FalsyError("too few"))      # raises ValueError, expected FalsyError
mi.one([1, 2], too_long=FalsyError("too many"))  # raises ValueError, expected FalsyError
mi.only([1, 2], too_long=FalsyError("too many")) # raises ValueError, expected FalsyError
```

Also: when a custom `too_long` exception is given, the default error message should not be built,
because building it calls `repr()` on the items.
