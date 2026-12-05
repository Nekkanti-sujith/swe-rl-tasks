"""Hidden verifier tests: relativedelta(yearday=n) lands on ordinal day n for every year,
any start date, date and datetime, and combined with other fields."""
import calendar
from datetime import date, datetime, timedelta

import pytest
from hypothesis import given, settings, strategies as st

from dateutil.relativedelta import relativedelta

SETTINGS = settings(max_examples=400, deadline=None, derandomize=True)

year = st.integers(min_value=1, max_value=9998)


@SETTINGS
@given(year, st.integers(min_value=1, max_value=366), st.integers(min_value=0, max_value=364))
def test_yearday_is_ordinal_from_any_start(y, n, offset):
    if n == 366 and not calendar.isleap(y):
        return
    start = date(y, 1, 1) + timedelta(days=offset)
    assert start + relativedelta(yearday=n) == date(y, 1, 1) + timedelta(days=n - 1)


@SETTINGS
@given(year.filter(calendar.isleap), st.integers(0, 23), st.integers(0, 59))
def test_last_day_of_leap_year_datetime(y, h, m):
    start = datetime(y, 6, 15, h, m)
    assert start + relativedelta(yearday=366) == datetime(y, 12, 31, h, m)


@SETTINGS
@given(year.filter(calendar.isleap))
def test_yearday_366_with_years_offset(y):
    target = y + 4 if calendar.isleap(y + 4) and y + 4 <= 9999 else None
    if target is None:
        return
    assert date(y, 3, 1) + relativedelta(years=4, yearday=366) == date(target, 12, 31)


@SETTINGS
@given(year, st.integers(min_value=1, max_value=365))
def test_nlyearday_unchanged(y, n):
    expected_md = date(2001, 1, 1) + timedelta(days=n - 1)
    got = date(y, 1, 1) + relativedelta(nlyearday=n)
    assert (got.month, got.day) == (expected_md.month, expected_md.day)


@pytest.mark.parametrize("n", [59, 60, 61, 365, 366])
@pytest.mark.parametrize("y", [1600, 1996, 2004, 2096, 2400])
def test_boundaries_in_leap_years(y, n):
    assert date(y, 1, 1) + relativedelta(yearday=n) == date(y, 1, 1) + timedelta(days=n - 1)


def test_out_of_range_still_rejected():
    with pytest.raises(ValueError):
        relativedelta(yearday=367)
