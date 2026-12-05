# `Bag.retainAll` removes all copies when the other bag has more copies

```java
Bag<String> bag = new HashBag<>();
bag.add("A", 2);
Bag<String> other = new HashBag<>();
other.add("A", 5);
bag.retainAll(other);
bag.getCount("A");   // 0  expected 2
```

`retainAll` should respect cardinality: keep min(our count, their count).
