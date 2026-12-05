#!/usr/bin/env python3
"""Write tasks/<id>/task.md: the issue-style report the agent sees.
Written from the upstream fix commit's description and the upstream regression test's example.
Never reveals the fix or the hidden verifier inputs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

T = {
"py-moreitertools-one-falsy-exception": """# `one()` / `only()` ignore a custom exception whose instances are falsy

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
""",
"py-moreitertools-split-maxsplit-zero": """# `split_before` / `split_after` / `split_when` yield `[[]]` for empty input when `maxsplit=0`

With `maxsplit=-1` an empty input produces no chunks, but with `maxsplit=0` it produces one empty chunk:

```python
list(mi.split_before([], lambda x: x, maxsplit=0))   # [[]]  expected []
list(mi.split_after([], lambda x: x, maxsplit=0))    # [[]]  expected []
list(mi.split_when("", lambda a, b: a != b, maxsplit=0))  # [[]]  expected []
```

This should match `str.split` semantics and the `maxsplit=-1` behaviour.
""",
"py-humanize-intword-carry": """# `intword()` shows "1000.0 sextillion" instead of carrying to the next unit for large values

When rounding pushes the mantissa to 1000, `intword` should move to the next unit. This works for small
numbers but not for very large ones:

```python
humanize.intword(10**24 - 1)   # '1000.0 sextillion'  expected '1.0 septillion'
```
""",
"py-humanize-naturalsize-rollover": """# `naturalsize()` shows "1000.0 kB" instead of "1.0 MB" at unit boundaries

The suffix is chosen before rounding, so values just below a boundary render with a mantissa of 1000:

```python
humanize.naturalsize(999999)               # '1000.0 kB'  expected '1.0 MB'
humanize.naturalsize(1024**2 - 1, True)    # '1024.0 KiB' expected '1.0 MiB'
```
""",
"py-boltons-bytes2human-1024": """# `bytes2human` does not roll over at exact powers of 1024

```python
from boltons.strutils import bytes2human
bytes2human(1024)       # '1024B'  expected '1K'
bytes2human(1024 ** 2)  # '1024K'  expected '1M'
```

Values just below a boundary (e.g. 1023) should stay in the smaller unit.
""",
"py-boltons-singularize-ss": """# `singularize()` mangles words that end in a double "s"

Words like "glass", "boss" or "kiss" are already singular, but `singularize` strips the last letter:

```python
from boltons.strutils import singularize
singularize('glass')   # 'glas'  expected 'glass'
singularize('Glasses') # 'Glass' (correct) -- but singularize('Glass') gives 'Glas'
```

Case should be preserved as elsewhere in `singularize`.
""",
"py-cachetools-setitem-overevict": """# `Cache.__setitem__` evicts other items when growing an existing key, even though it fits

When an existing key is assigned a larger value, the cache reserves the *full* new size instead of only
the difference, so it evicts entries unnecessarily:

```python
cache = cachetools.Cache(maxsize=10, getsizeof=lambda x: x)
cache[3] = 3
cache[4] = 4
cache[4] = 7      # total is now 3 + 7 = 10 <= maxsize
3 in cache        # False -- expected True, nothing needed to be evicted
```
""",
"py-cachetools-tlru-stale-overwrite": """# `TLRUCache` silently keeps the old value when a key is overwritten with an already-expired value

If the new value's time-to-use is already expired, the assignment is skipped -- but the *previous* value
stays in the cache, so the caller keeps reading stale data:

```python
cache = TLRUCache(maxsize=2, ttu=lambda k, v, t: t + v, timer=my_timer)
cache[1] = 5
cache[1] = 0      # expires immediately
cache.get(1)      # 5 -- expected None; the key should no longer be present
```
""",
"py-dateutil-yearday-366": """# `relativedelta(yearday=366)` resolves to December 30 in leap years

`yearday=n` should land on day n of the year. Day 366 of a leap year lands one day early:

```python
from datetime import date
from dateutil.relativedelta import relativedelta
date(2024, 1, 1) + relativedelta(yearday=366)   # date(2024, 12, 30)  expected date(2024, 12, 31)
```
""",
"py-semver-bump-build-digitless": """# `bump_build()` returns an unchanged version when the build metadata has no digits

```python
from semver import Version
Version.parse("1.2.3+alpha").bump_build()   # 1.2.3+alpha (unchanged)
```

Bumping must always change the build part. The analogous prerelease case was fixed by appending ".0"
when there is no number to increment; `bump_build()` should behave the same way.
""",
"py-toolz-interpose-empty": """# `interpose()` raises `StopIteration` on an empty sequence

```python
from toolz import interpose
list(interpose("a", []))   # raises StopIteration, expected []
```
""",
"py-pyparsing-datetime-fraction": """# `pyparsing_common.as_datetime` mis-scales fractional seconds

```python
import pyparsing as pp
ppc = pp.pyparsing_common
expr = ppc.iso8601_datetime().add_parse_action(ppc.as_datetime)
expr.parse_string("1997-07-16T19:20:30.45")[0].microsecond   # 449  expected 450000
```

0.45 seconds is 450000 microseconds.
""",
"py-marshmallow-url-fragment": """# `validate.URL` rejects a fragment directly after the host

A URL with an empty path followed by a fragment is valid, but is rejected:

```python
from marshmallow import validate
validate.URL()("http://example.org#fragment")   # raises ValidationError, expected to pass
```
""",
"py-tabulate-wrap-wide-char": """# Text wrapping hangs forever on wide characters when the width is 1

Wrapping text that contains wide (2-column) characters, such as Korean or Chinese, into a column narrower
than one character never terminates:

```python
from tabulate import _CustomTextWrap as CTW
CTW(width=1).wrap("한글")   # never returns
```

Wrapped lines should also never exceed the requested display width when that is possible.
""",
"java-lang-split-trailing-empty": """# `StringUtils.splitByWholeSeparator` returns a trailing empty token

Leading and adjacent separators produce no empty tokens, but a trailing separator does:

```java
StringUtils.splitByWholeSeparator("a:b:", ":")   // ["a", "b", ""]  expected ["a", "b"]
```

`splitByWholeSeparatorPreserveAllTokens` should keep preserving all tokens.
""",
"java-lang-indexofdifference-surrogate": """# `StringUtils.indexOfDifference` can split a surrogate pair

U+10400 and U+10401 share the same high surrogate. The reported difference index points into the middle
of the pair:

```java
String a = new String(Character.toChars(0x10400));
String b = new String(Character.toChars(0x10401));
StringUtils.indexOfDifference(a, b);   // 1  expected 0
StringUtils.difference(a, b);          // a lone low surrogate, expected b
StringUtils.getCommonPrefix(a, b);     // a lone high surrogate, expected ""
```
""",
"java-lang-bitfield-sign": """# `BitField.getValue` sign-extends fields that include the top bit

```java
new BitField(0x80000000).getValue(-1);              // -1  expected 1
new BitField(0x8000000000000000L).getValue(-1L);    // -1  expected 1
```

The selected bits should be returned as an unsigned number.
""",
"java-collections-bag-retainall": """# `Bag.retainAll` removes all copies when the other bag has more copies

```java
Bag<String> bag = new HashBag<>();
bag.add("A", 2);
Bag<String> other = new HashBag<>();
other.add("A", 5);
bag.retainAll(other);
bag.getCount("A");   // 0  expected 2
```

`retainAll` should respect cardinality: keep min(our count, their count).
""",
"java-csv-trailing-empty-quoted": """# A quoted empty last field is dropped when `trailingDelimiter` is enabled

With `setTrailingDelimiter(true)`, the empty field created by a trailing delimiter is dropped. But a
quoted empty field (`""`) is a real value and is dropped too:

```java
CSVFormat format = CSVFormat.DEFAULT.builder().setTrailingDelimiter(true).get();
CSVParser.parse("a,b,\\"\\"", format).iterator().next().size();   // 2  expected 3
```
""",
"java-jsoup-doctype-quote": """# XML doctype system identifiers containing a double quote are serialized incorrectly

```java
String xml = "<!DOCTYPE root SYSTEM 'a\\"b.dtd'>";
Jsoup.parse(xml, "", Parser.xmlParser()).childNode(0).outerHtml();
// <!DOCTYPE root SYSTEM "a"b.dtd">   -- broken: the quote inside the identifier ends it early
```

The output should be valid and round-trip to the same identifier.
""",
}

for tid, body in T.items():
    p = ROOT / "tasks" / tid / "task.md"
    if not p.parent.exists():
        raise SystemExit(f"missing task dir {tid}")
    p.write_text(body)
    print("wrote", p.relative_to(ROOT))
