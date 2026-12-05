# `singularize()` mangles words that end in a double "s"

Words like "glass", "boss" or "kiss" are already singular, but `singularize` strips the last letter:

```python
from boltons.strutils import singularize
singularize('glass')   # 'glas'  expected 'glass'
singularize('Glasses') # 'Glass' (correct) -- but singularize('Glass') gives 'Glas'
```

Case should be preserved as elsewhere in `singularize`.
