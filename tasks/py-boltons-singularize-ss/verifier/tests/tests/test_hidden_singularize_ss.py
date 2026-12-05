"""Hidden verifier tests: singularize() leaves any word ending in 'ss' unchanged (any letters,
any casing) and is idempotent on 'sses' plurals."""
import pytest
from hypothesis import assume, given, settings, strategies as st

from boltons.strutils import singularize, pluralize

SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)

stem = st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=8)


def recase(word, mask):
    return "".join(c.upper() if m else c for c, m in zip(word, mask))


@SETTINGS
@given(stem, st.lists(st.booleans(), min_size=10, max_size=10))
def test_double_s_words_are_already_singular(prefix, mask):
    word = prefix + "ss"
    assume(not word.endswith("sss"))
    cased = recase(word, mask)
    assert singularize(cased) == cased


@SETTINGS
@given(stem, st.sampled_from(["lower", "upper", "title"]))
def test_sses_plural_round_trip_and_idempotent(prefix, case):
    singular = prefix + "ss"
    assume(not singular.endswith("sss"))
    plural = getattr(singular + "es", case)()
    once = singularize(plural)
    assert once == getattr(singular, case)()
    assert singularize(once) == once


@pytest.mark.parametrize("word", ["mess", "Press", "fortress", "WITNESS", "gloss", "bypass", "mistress"])
def test_more_double_s_words(word):
    assert singularize(word) == word


@pytest.mark.parametrize("plural,singular", [
    ("cats", "cat"), ("Dogs", "Dog"), ("buses", "bus"), ("parties", "party"), ("days", "day"),
])
def test_ordinary_plurals_unchanged(plural, singular):
    assert singularize(plural) == singular


@SETTINGS
@given(stem)
def test_pluralize_then_singularize_double_s(prefix):
    word = prefix + "ss"
    assume(not word.endswith("sss"))
    assert singularize(pluralize(word)) == word
