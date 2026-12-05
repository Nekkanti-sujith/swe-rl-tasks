# `StringUtils.splitByWholeSeparator` returns a trailing empty token

Leading and adjacent separators produce no empty tokens, but a trailing separator does:

```java
StringUtils.splitByWholeSeparator("a:b:", ":")   // ["a", "b", ""]  expected ["a", "b"]
```

`splitByWholeSeparatorPreserveAllTokens` should keep preserving all tokens.
