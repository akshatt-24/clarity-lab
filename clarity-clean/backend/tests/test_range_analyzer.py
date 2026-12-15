import pytest

from backend.app.services.range_analyzer import analyze_range


@pytest.mark.parametrize("value,rng,expected", [
    ("6.3", "< 5.7", "HIGH"),
    ("5.7", "< 5.7", "HIGH"),
    ("5.0", "< 5.7", "NORMAL"),
    ("134.1", "< 116", "HIGH"),
    ("7000", "4,000 - 11,000", "NORMAL"),
    ("11,200", "4,000 - 11,000", "HIGH"),
    ("13", "13.0 - 17.0 g/dL", "NORMAL"),
    ("11", "12.5 -18", "LOW"),
    ("3.88", "5.0 - 10.0", "LOW"),
    ("35", "> 40", "LOW"),
    ("45", "> 40", "NORMAL"),
    ("5", "Up to 5", "NORMAL"),
    ("5.1", "Up to 5", "HIGH"),
    ("4.8", "Adult(Male) 4.5 - 6.5", "NORMAL"),
    ("abc", "1 - 2", "UNKNOWN"),
    ("1", "see note", "UNKNOWN"),
])
def test_analyze_range(value, rng, expected):
    assert analyze_range(value, rng) == expected
