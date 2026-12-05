"""Hidden verifier tests: ppc.as_datetime maps any 1-6 digit fractional second to exact microseconds."""
from datetime import datetime

import pytest
from hypothesis import given, settings, strategies as st

import pyparsing as pp

ppc = pp.pyparsing_common
SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)
PARSER = ppc.iso8601_datetime().add_parse_action(ppc.as_datetime)


def parse(text):
    return PARSER.parse_string(text, parse_all=True)[0]


@SETTINGS
@given(st.datetimes(min_value=datetime(1000, 1, 1), max_value=datetime(9999, 12, 31)),
       st.integers(min_value=1, max_value=6), st.sampled_from(["T", " "]))
def test_fraction_digits_become_exact_microseconds(dt, digits, sep):
    frac = f"{dt.microsecond:06d}"[:digits]
    text = dt.strftime(f"%Y-%m-%d{sep}%H:%M:%S") + "." + frac
    assert parse(text) == dt.replace(microsecond=int(frac.ljust(6, "0")))


@SETTINGS
@given(st.datetimes(min_value=datetime(1000, 1, 1), max_value=datetime(9999, 12, 31)))
def test_whole_seconds_and_missing_seconds(dt):
    assert parse(dt.strftime("%Y-%m-%dT%H:%M:%S")) == dt.replace(microsecond=0)
    assert parse(dt.strftime("%Y-%m-%dT%H:%M")) == dt.replace(second=0, microsecond=0)


@pytest.mark.parametrize("text,micro", [
    ("2020-02-29T23:59:59.1", 100000), ("2020-02-29T23:59:59.000001", 1),
    ("2020-02-29T23:59:59.999999", 999999), ("2020-02-29T23:59:59.123456", 123456),
    ("2020-02-29T23:59:59.05", 50000),
])
def test_specific_fractions(text, micro):
    assert parse(text).microsecond == micro
