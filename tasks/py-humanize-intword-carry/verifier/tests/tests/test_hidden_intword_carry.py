"""Hidden verifier tests: intword() carries to the next unit whenever the rounded mantissa
reaches 1000, for every magnitude and format. Oracle: exact Fraction arithmetic."""
from fractions import Fraction

from hypothesis import given, settings, strategies as st

import humanize

SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)

UNITS = ["thousand", "million", "billion", "trillion", "quadrillion", "quintillion",
         "sextillion", "septillion", "octillion", "nonillion", "decillion"]
POWER = {u: 10 ** (3 * (i + 1)) for i, u in enumerate(UNITS)}
FORMATS = {"%.1f": 1, "%.0f": 0, "%.2f": 2, "%.3f": 3}


def parse(rendered):
    mantissa, unit = rendered.split(" ", 1)
    return Fraction(mantissa), unit


@SETTINGS
@given(st.integers(min_value=10**6, max_value=10**33 - 1), st.sampled_from(sorted(FORMATS)))
def test_mantissa_below_1000_and_close(value, fmt):
    m, unit = parse(humanize.intword(value, fmt))
    assert unit in POWER, unit
    assert 1 <= m < 1000, (value, fmt, m, unit)
    exact = Fraction(value, POWER[unit])
    assert abs(m - exact) <= Fraction(1, 2 * 10 ** FORMATS[fmt]) + Fraction(1, 10**9)


@SETTINGS
@given(st.integers(min_value=3, max_value=11), st.integers(min_value=1, max_value=10**7),
       st.sampled_from(sorted(FORMATS)))
def test_just_below_a_power_carries(k, below, fmt):
    value = 10 ** (3 * k) - below
    m, unit = parse(humanize.intword(value, fmt))
    assert m < 1000
    if Fraction(value, POWER[UNITS[k - 2]]) >= 1000 - Fraction(1, 2 * 10 ** FORMATS[fmt]):
        assert (m, unit) == (1, UNITS[k - 1])


def test_documented_gap_above_decillion_unchanged():
    assert humanize.intword(10**36) == "1000.0 decillion"
    assert humanize.intword(10**36 - 1) == "1000.0 decillion"
