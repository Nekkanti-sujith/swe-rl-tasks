# `bump_build()` returns an unchanged version when the build metadata has no digits

```python
from semver import Version
Version.parse("1.2.3+alpha").bump_build()   # 1.2.3+alpha (unchanged)
```

Bumping must always change the build part. The analogous prerelease case was fixed by appending ".0"
when there is no number to increment; `bump_build()` should behave the same way.
