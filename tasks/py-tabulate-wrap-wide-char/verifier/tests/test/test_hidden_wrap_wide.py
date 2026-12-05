"""Hidden verifier tests: _CustomTextWrap terminates and preserves text for any mix of wide and
narrow chars, any width, with or without ANSI codes. Timeouts turn a hang into a fast failure."""
import pytest
import wcwidth
from hypothesis import given, settings, strategies as st

from tabulate import _CustomTextWrap as CTW, _strip_ansi

SETTINGS = settings(max_examples=150, deadline=None, derandomize=True)
WIDE = "한글테스트中文字符日本語"
NARROW = "abcXYZ019"
text = st.text(alphabet=WIDE + NARROW, min_size=1, max_size=12)


@pytest.mark.timeout(30)
@SETTINGS
@given(text, st.integers(min_value=1, max_value=8))
def test_terminates_and_preserves_text(s, width):
    lines = CTW(width=width).wrap(s)
    assert "".join(lines) == s
    for line in lines:
        assert wcwidth.wcswidth(line) <= width or len(line) == 1, (s, width, lines)


@pytest.mark.timeout(30)
@SETTINGS
@given(text)
def test_width_one_puts_one_char_per_line(s):
    assert CTW(width=1).wrap(s) == list(s)


@pytest.mark.timeout(30)
@pytest.mark.parametrize("s", ["中文", "日本語", "\x1b[31m한글\x1b[0m", "a中b"])
def test_width_one_specific(s):
    lines = CTW(width=1).wrap(s)
    assert "".join(_strip_ansi(line) for line in lines) == _strip_ansi(s)
