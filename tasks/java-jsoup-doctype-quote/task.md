# XML doctype system identifiers containing a double quote are serialized incorrectly

```java
String xml = "<!DOCTYPE root SYSTEM 'a\"b.dtd'>";
Jsoup.parse(xml, "", Parser.xmlParser()).childNode(0).outerHtml();
// <!DOCTYPE root SYSTEM "a"b.dtd">   -- broken: the quote inside the identifier ends it early
```

The output should be valid and round-trip to the same identifier.
