# A quoted empty last field is dropped when `trailingDelimiter` is enabled

With `setTrailingDelimiter(true)`, the empty field created by a trailing delimiter is dropped. But a
quoted empty field (`""`) is a real value and is dropped too:

```java
CSVFormat format = CSVFormat.DEFAULT.builder().setTrailingDelimiter(true).get();
CSVParser.parse("a,b,\"\"", format).iterator().next().size();   // 2  expected 3
```
