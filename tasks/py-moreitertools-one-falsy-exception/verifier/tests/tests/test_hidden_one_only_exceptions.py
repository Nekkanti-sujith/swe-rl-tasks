"""Hidden verifier tests: one()/only() must raise any user-supplied exception, however falsy."""
from itertools import count

import pytest
from hypothesis import given, settings, strategies as st

import more_itertools as mi

SETTINGS = settings(max_examples=200, deadline=None, derandomize=True)


def make_exception(kind, name, base):
    if kind == "bool":
        body = {"__bool__": lambda self: False}
    elif kind == "len":
        body = {"__len__": lambda self: 0}
    else:
        body = {}
    return type(name, (base,), body)


exc_kind = st.sampled_from(["bool", "len", "truthy"])
exc_name = st.from_regex(r"[A-Z][A-Za-z0-9]{0,15}Error", fullmatch=True)
exc_base = st.sampled_from([Exception, ValueError, LookupError, RuntimeError, ArithmeticError])
message = st.text(max_size=20)


@SETTINGS
@given(exc_kind, exc_name, exc_base, message, st.integers(min_value=2, max_value=50))
def test_one_too_long_raises_given_instance(kind, name, base, msg, n):
    cls = make_exception(kind, name, base)
    exc = cls(msg)
    with pytest.raises(cls) as info:
        mi.one(range(n), too_long=exc)
    assert info.value is exc


@SETTINGS
@given(exc_kind, exc_name, exc_base, message)
def test_one_too_short_raises_given_instance(kind, name, base, msg):
    cls = make_exception(kind, name, base)
    exc = cls(msg)
    with pytest.raises(cls) as info:
        mi.one(iter(()), too_short=exc)
    assert info.value is exc


@SETTINGS
@given(exc_kind, exc_name, exc_base, message, st.integers(min_value=2, max_value=50))
def test_only_too_long_raises_given_instance(kind, name, base, msg, n):
    cls = make_exception(kind, name, base)
    exc = cls(msg)
    with pytest.raises(cls) as info:
        mi.only(iter(range(n)), too_long=exc)
    assert info.value is exc


@SETTINGS
@given(st.lists(st.integers(), max_size=5))
def test_defaults_unchanged(items):
    if len(items) == 1:
        assert mi.one(items) == items[0]
        assert mi.only(items) == items[0]
    elif not items:
        with pytest.raises(ValueError):
            mi.one(items)
        assert mi.only(items, default="d") == "d"
    else:
        with pytest.raises(ValueError):
            mi.one(items)
        with pytest.raises(ValueError):
            mi.only(items)


def test_exception_class_still_accepted():
    with pytest.raises(KeyError):
        mi.one([], too_short=KeyError)
    with pytest.raises(KeyError):
        mi.one([1, 2], too_long=KeyError)
    with pytest.raises(KeyError):
        mi.only([1, 2], too_long=KeyError)


def test_one_consumes_at_most_two_items():
    it = count()
    with pytest.raises(ValueError):
        mi.one(it)
    assert next(it) == 2
