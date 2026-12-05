# `validate.URL` rejects a fragment directly after the host

A URL with an empty path followed by a fragment is valid, but is rejected:

```python
from marshmallow import validate
validate.URL()("http://example.org#fragment")   # raises ValidationError, expected to pass
```
