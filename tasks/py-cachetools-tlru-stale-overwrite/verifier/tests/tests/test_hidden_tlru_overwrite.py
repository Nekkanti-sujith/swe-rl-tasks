"""Hidden verifier tests: model-based TLRUCache check. An item is visible iff now < expires;
assigning an already-expired value removes the key."""
from hypothesis import given, settings, strategies as st

from cachetools import TLRUCache

SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)


class Clock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now


op = st.one_of(
    st.tuples(st.just("set"), st.integers(0, 4), st.integers(-2, 4)),
    st.tuples(st.just("tick"), st.integers(0, 3), st.just(0)),
    st.tuples(st.just("get"), st.integers(0, 4), st.just(0)),
)


@SETTINGS
@given(st.lists(op, min_size=1, max_size=30))
def test_matches_model(ops):
    clock = Clock()
    cache = TLRUCache(maxsize=100, ttu=lambda k, v, t: t + v, timer=clock)
    model = {}
    for name, a, b in ops:
        if name == "set":
            expires = clock.now + b
            cache[a] = b
            if clock.now < expires:
                model[a] = (b, expires)
            else:
                model.pop(a, None)
        elif name == "tick":
            clock.now += a
        else:
            alive = a in model and clock.now < model[a][1]
            assert cache.get(a) == (model[a][0] if alive else None), (ops, a)

        alive = {k: v for k, (v, e) in model.items() if clock.now < e}
        for k in range(5):
            assert (k in cache) == (k in alive), (ops, k)
        cache.expire()
        assert dict(cache.items()) == alive, ops
        assert len(cache) == cache.currsize == len(alive)


def test_overwrite_with_expired_on_any_key():
    clock = Clock()
    cache = TLRUCache(maxsize=10, ttu=lambda k, v, t: t + v, timer=clock)
    for key in ("x", 7, (1, 2)):
        cache[key] = 3
        cache[key] = -1
        assert key not in cache
    assert len(cache) == 0 and cache.currsize == 0
