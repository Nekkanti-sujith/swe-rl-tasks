"""Hidden verifier tests: bump_build() always changes the build part, for any build metadata
from the SemVer alphabet [0-9A-Za-z-], dot-separated."""
import re

import pytest
from hypothesis import given, settings, strategies as st

from semver import Version

SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)

letters_ident = st.from_regex(r"[A-Za-z-]{1,8}", fullmatch=True)
any_ident = st.from_regex(r"[0-9A-Za-z-]{1,8}", fullmatch=True)
digitless_build = st.lists(letters_ident, min_size=1, max_size=4).map(".".join)
any_build = st.lists(any_ident, min_size=1, max_size=4).map(".".join)
prerelease = st.one_of(st.none(), st.from_regex(r"(alpha|beta|rc)(\.[0-9]{1,2})?", fullmatch=True))


@SETTINGS
@given(digitless_build, prerelease)
def test_digitless_build_gets_dot_zero(build, pre):
    v = Version(1, 2, 3, pre, build)
    bumped = v.bump_build()
    assert bumped.build == build + ".0"
    assert (bumped.major, bumped.minor, bumped.patch, bumped.prerelease) == (1, 2, 3, pre)


@SETTINGS
@given(any_build)
def test_bump_always_changes_build(build):
    v = Version(0, 0, 1, None, build)
    assert v.bump_build().build != build


@SETTINGS
@given(any_build)
def test_bump_with_digits_increments_last_number(build):
    if not re.search(r"\d", build):
        return
    last = list(re.finditer(r"\d+", build))[-1]
    digits, nxt = last.group(), str(int(last.group()) + 1)
    # semver keeps the zero-padded width of the number it increments ("009" -> "010")
    bumped = digits[: max(len(digits) - len(nxt), 0)] + nxt
    expected = build[: last.start()] + bumped + build[last.end():]
    assert Version(0, 0, 1, None, build).bump_build().build == expected


@SETTINGS
@given(digitless_build, st.integers(min_value=1, max_value=5))
def test_repeated_bumps_count_up(build, times):
    v = Version(2, 0, 0, None, build)
    for _ in range(times):
        v = v.bump_build()
    assert v.build == f"{build}.{times - 1}"


@pytest.mark.parametrize("build", ["exp-sha", "a-b-c", "x.y-z", "Build", "--"])
def test_hyphenated_and_cased(build):
    assert Version.parse(f"1.0.0+{build}").bump_build().build == build + ".0"
