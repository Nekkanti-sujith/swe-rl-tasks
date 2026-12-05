"""Hidden verifier tests: URL validator accepts a fragment right after host/port for any parts;
whitespace stays invalid."""
import pytest
from hypothesis import given, settings, strategies as st

from marshmallow import ValidationError, validate

SETTINGS = settings(max_examples=300, deadline=None, derandomize=True)
scheme = st.sampled_from(["http", "https", "ftp", "ftps"])
host = st.sampled_from(["example.org", "a-b.example.com", "localhost", "127.0.0.1", "sub.domain.io"])
port = st.one_of(st.just(""), st.integers(1, 65535).map(lambda p: f":{p}"))
frag = st.from_regex(r"[A-Za-z0-9\-._~!$&'()*+,;=:@/?%]{1,20}", fullmatch=True)
query = st.one_of(st.just(""), st.from_regex(r"\?[a-z0-9=&]{1,10}", fullmatch=True))


@SETTINGS
@given(scheme, host, port, query, frag)
def test_absolute_url_with_fragment_after_empty_path(s, h, p, q, f):
    url = f"{s}://{h}{p}{q}#{f}"
    assert validate.URL()(url) == url


@SETTINGS
@given(frag)
def test_relative_fragment_only(f):
    assert validate.URL(relative=True, absolute=False)(f"#{f}") == f"#{f}"


@SETTINGS
@given(scheme, host, frag)
def test_relative_or_absolute_with_fragment(s, h, f):
    v = validate.URL(relative=True)
    assert v(f"{s}://{h}#{f}") == f"{s}://{h}#{f}"
    assert v(f"#{f}") == f"#{f}"


@pytest.mark.parametrize("url", ["http://example.org#frag ment", "http://example.org# frag",
                                 "http://example.org#\tfrag", "http://exa mple.org#frag"])
def test_whitespace_still_rejected(url):
    with pytest.raises(ValidationError):
        validate.URL()(url)
