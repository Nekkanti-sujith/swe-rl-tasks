"""Hidden verifier tests: naturalsize() never shows a mantissa >= base while a larger suffix
exists -- for any value, sign, binary/gnu mode and format."""
from fractions import Fraction

import pytest
from hypothesis import given, settings, strategies as st

import humanize

SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)

DEC = ["kB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB", "RB", "QB"]
BIN = ["KiB", "MiB", "GiB", "TiB", "PiB", "EiB", "ZiB", "YiB", "RiB", "QiB"]
GNU = ["K", "M", "G", "T", "P", "E", "Z", "Y", "R", "Q"]
FORMATS = {"%.1f": 1, "%.0f": 0, "%.3f": 3}


def split(rendered, gnu):
    if gnu:
        return Fraction(rendered[:-1]), rendered[-1]
    m, unit = rendered.split(" ")
    return Fraction(m), unit


@SETTINGS
@given(st.integers(min_value=1, max_value=10**27), st.sampled_from(["dec", "bin", "gnu"]),
       st.sampled_from(sorted(FORMATS)), st.booleans())
def test_mantissa_below_base(n, mode, fmt, negative):
    binary, gnu = mode != "dec", mode == "gnu"
    base, units = (1024, GNU if gnu else BIN) if binary else (1000, DEC)
    value = -n if negative else n
    out = humanize.naturalsize(value, binary=binary, gnu=gnu, format=fmt)
    if abs(value) < base:
        return
    m, unit = split(out, gnu)
    assert unit in units, out
    exp = units.index(unit) + 1
    assert abs(m) < base or exp == len(units), (value, mode, fmt, out)
    exact = Fraction(value, base**exp)
    assert abs(m - exact) <= Fraction(1, 2 * 10 ** FORMATS[fmt]) + Fraction(1, 10**9), out


@pytest.mark.parametrize("value,kw,expected", [
    (999_950, {}, "1.0 MB"),
    (-999_999, {}, "-1.0 MB"),
    (999_950_000_000_000, {}, "1.0 PB"),
    (1024**4 - 1, {"binary": True}, "1.0 TiB"),
    (-(1024**2 - 1), {"binary": True}, "-1.0 MiB"),
    (1024**3 - 1, {"gnu": True}, "1.0G"),
    (999_499, {"format": "%.0f"}, "999 kB"),
    (999_500, {"format": "%.0f"}, "1 MB"),
])
def test_specific_boundaries(value, kw, expected):
    assert humanize.naturalsize(value, **kw) == expected


def test_largest_suffix_does_not_overflow():
    out = humanize.naturalsize(1000**10 * 999.99)
    assert out.endswith("QB")
