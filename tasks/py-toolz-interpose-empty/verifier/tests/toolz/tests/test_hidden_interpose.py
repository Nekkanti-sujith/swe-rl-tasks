"""Hidden verifier tests: interpose() works for every input type and length and returns an iterator."""
import pytest
from hypothesis import given, settings, strategies as st

from toolz import interpose

SETTINGS = settings(max_examples=200, deadline=None, derandomize=True)
WRAPPERS = {"list": list, "tuple": tuple, "iter": lambda xs: iter(list(xs)), "gen": lambda xs: (x for x in xs)}


def oracle(el, xs):
    out = []
    for i, x in enumerate(xs):
        if i:
            out.append(el)
        out.append(x)
    return out


@SETTINGS
@given(st.integers(), st.lists(st.integers(), max_size=10), st.sampled_from(sorted(WRAPPERS)))
def test_matches_oracle(el, xs, wrap):
    result = interpose(el, WRAPPERS[wrap](xs))
    assert iter(result) is result, "interpose must return an iterator"
    assert list(result) == oracle(el, xs)


@pytest.mark.parametrize("empty", [[], (), "", iter([]), (x for x in []), range(0), {}])
def test_every_kind_of_empty(empty):
    assert next(interpose("sep", empty), "done") == "done"


@pytest.mark.parametrize("single", [[1], (1,), "a", iter([1]), range(1)])
def test_single_element(single):
    assert len(list(interpose("sep", single))) == 1
