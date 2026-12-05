"""Hidden verifier tests: split_before/after/when with maxsplit=0 on every input type and length."""
import pytest
from hypothesis import given, settings, strategies as st

import more_itertools as mi

SETTINGS = settings(max_examples=200, deadline=None, derandomize=True)

WRAPPERS = {
    "list": list,
    "tuple": tuple,
    "iter": lambda xs: iter(list(xs)),
    "gen": lambda xs: (x for x in xs),
}

SPLITTERS = {
    "split_before": lambda it, ms: mi.split_before(it, lambda x: x % 3 == 0, maxsplit=ms),
    "split_after": lambda it, ms: mi.split_after(it, lambda x: x % 3 == 0, maxsplit=ms),
    "split_when": lambda it, ms: mi.split_when(it, lambda a, b: a > b, maxsplit=ms),
}


@SETTINGS
@given(st.lists(st.integers(min_value=-20, max_value=20), max_size=12),
       st.sampled_from(sorted(WRAPPERS)), st.sampled_from(sorted(SPLITTERS)))
def test_maxsplit_zero_is_whole_input_or_nothing(xs, wrap, name):
    got = list(SPLITTERS[name](WRAPPERS[wrap](xs), 0))
    assert got == ([xs] if xs else [])


@SETTINGS
@given(st.lists(st.integers(min_value=-20, max_value=20), max_size=12),
       st.integers(min_value=-1, max_value=5), st.sampled_from(sorted(SPLITTERS)))
def test_chunks_concatenate_back_to_input(xs, maxsplit, name):
    chunks = list(SPLITTERS[name](iter(xs), maxsplit))
    assert [x for c in chunks for x in c] == xs
    assert all(c for c in chunks)
    if maxsplit >= 0:
        assert len(chunks) <= maxsplit + 1


@pytest.mark.parametrize("name", sorted(SPLITTERS))
@pytest.mark.parametrize("empty", [[], (), "", iter([]), (x for x in [])])
def test_every_kind_of_empty(name, empty):
    assert list(SPLITTERS[name](empty, 0)) == []


@pytest.mark.parametrize("name", sorted(SPLITTERS))
def test_single_element(name):
    assert list(SPLITTERS[name]([9], 0)) == [[9]]
    assert list(SPLITTERS[name](iter([9]), 0)) == [[9]]
