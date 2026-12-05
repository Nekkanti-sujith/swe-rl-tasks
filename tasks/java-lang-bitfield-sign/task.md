# `BitField.getValue` sign-extends fields that include the top bit

```java
new BitField(0x80000000).getValue(-1);              // -1  expected 1
new BitField(0x8000000000000000L).getValue(-1L);    // -1  expected 1
```

The selected bits should be returned as an unsigned number.
