# `StringUtils.indexOfDifference` can split a surrogate pair

U+10400 and U+10401 share the same high surrogate. The reported difference index points into the middle
of the pair:

```java
String a = new String(Character.toChars(0x10400));
String b = new String(Character.toChars(0x10401));
StringUtils.indexOfDifference(a, b);   // 1  expected 0
StringUtils.difference(a, b);          // a lone low surrogate, expected b
StringUtils.getCommonPrefix(a, b);     // a lone high surrogate, expected ""
```
