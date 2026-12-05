"""Hidden verifier tests: bytes2human picks the largest unit whose size is <= |n|, B to Z.

Scope note: values >= 1024**8 (Y) are excluded. The upstream fix still renders 1024**8 as
"1024Z" (pre-existing limitation); the verifier must accept the real upstream fix."""
from fractions import Fraction

from hypothesis import given, settings, strategies as st

from boltons.strutils import bytes2human

SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)
SYMBOLS = "BKMGTPEZY"


def expected_unit(n):
    exp = 0
    while abs(n) >= 1024 ** (exp + 1):
        exp += 1
    return exp


@SETTINGS
@given(st.integers(min_value=-(1024**8 - 1), max_value=1024**8 - 1), st.integers(min_value=0, max_value=3))
def test_unit_is_largest_not_exceeding_value(n, ndigits):
    out = bytes2human(n, ndigits)
    exp = expected_unit(n)
    assert out[-1] == SYMBOLS[exp], (n, out)
    assert abs(Fraction(out[:-1]) - Fraction(n, 1024**exp)) <= Fraction(1, 2 * 10**ndigits) + Fraction(1, 10**6)


@SETTINGS
@given(st.integers(min_value=1, max_value=7), st.integers(min_value=1, max_value=1023),
       st.booleans(), st.integers(min_value=0, max_value=2))
def test_exact_multiples_of_every_power(k, mult, negative, ndigits):
    n = mult * 1024**k * (-1 if negative else 1)
    assert bytes2human(n, ndigits) == f"{n // 1024**k:.{ndigits}f}{SYMBOLS[k]}"


@SETTINGS
@given(st.integers(min_value=1, max_value=8))
def test_one_below_power_stays_in_smaller_unit(k):
    assert bytes2human(1024**k - 1)[-1] == SYMBOLS[k - 1]
