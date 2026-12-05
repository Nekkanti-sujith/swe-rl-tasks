"""Hidden verifier tests: model-based check of Cache.__setitem__ size accounting on every cache
class: currsize == sum of sizes <= maxsize, and no eviction when the update fits."""
import pytest
from hypothesis import given, settings, strategies as st

import cachetools

SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)


def first_choice(seq):
    return sorted(seq)[0]


FACTORIES = {
    "Cache": lambda m: cachetools.Cache(m, getsizeof=lambda v: v),
    "FIFOCache": lambda m: cachetools.FIFOCache(m, getsizeof=lambda v: v),
    "LRUCache": lambda m: cachetools.LRUCache(m, getsizeof=lambda v: v),
    "LFUCache": lambda m: cachetools.LFUCache(m, getsizeof=lambda v: v),
    "RRCache": lambda m: cachetools.RRCache(m, choice=first_choice, getsizeof=lambda v: v),
    "TTLCache": lambda m: cachetools.TTLCache(m, ttl=10**6, timer=lambda: 0, getsizeof=lambda v: v),
}

ops = st.lists(st.tuples(st.integers(0, 5), st.integers(0, 12)), min_size=1, max_size=25)


@SETTINGS
@given(st.sampled_from(sorted(FACTORIES)), st.integers(1, 15), ops)
def test_size_accounting_and_minimal_eviction(kind, maxsize, assignments):
    cache = FACTORIES[kind](maxsize)
    for key, size in assignments:
        before = dict(cache.items())
        if size > maxsize:
            with pytest.raises(ValueError):
                cache[key] = size
            assert dict(cache.items()) == before
            continue
        cache[key] = size
        after = dict(cache.items())
        assert cache[key] == size
        assert cache.currsize == sum(after.values()), (kind, before, key, size, after)
        assert cache.currsize <= maxsize
        if sum(before.values()) - before.get(key, 0) + size <= maxsize:
            lost = set(before) - set(after)
            assert not lost, f"{kind}: evicted {lost} although the update fit"


@pytest.mark.parametrize("kind", sorted(FACTORIES))
def test_grow_existing_key_that_is_next_victim(kind):
    cache = FACTORIES[kind](10)
    cache["a"] = 5
    cache["b"] = 5
    cache["a"] = 9
    assert cache["a"] == 9
    assert cache.currsize == sum(dict(cache.items()).values()) <= 10
