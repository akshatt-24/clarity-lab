import re

_NUM = re.compile(r"\d+(?:\.\d+)?")
_UPPER = re.compile(r"<|≤|\bup\s*to\b|\bupto\b|\bless\s+than\b|\bbelow\b|\bupper\b|\bmax", re.I)
_LOWER = re.compile(r">|≥|\bmore\s+than\b|\babove\b|\bgreater\b|\bmin", re.I)


def _to_float(text: str) -> float | None:
    try:
        return float(str(text).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def parse_range(reference_range: str):
    """Returns (low, high, high_inclusive); either bound may be None."""
    s = (reference_range or "").replace(",", "")
    s = re.sub(r"10\s*[\^*]\s*\d+", " ", s)      # units like 10^3/uL
    s = re.sub(r"(?<=[A-Za-z])\d+", "", s)        # units like mm3
    nums = [float(n) for n in _NUM.findall(s)]
    inclusive = bool(re.search(r"<=|≤|up\s*to|upto|max", s, re.I))
    if len(nums) == 1:
        if _UPPER.search(s):
            return None, nums[0], inclusive
        if _LOWER.search(s):
            return nums[0], None, True
        return None
    if len(nums) >= 2:
        low, high = nums[0], nums[1]
        if low > high:
            return None
        return low, high, True
    return None


def analyze_range(value: str, reference_range: str) -> str:
    val = _to_float(value)
    parsed = parse_range(reference_range)
    if val is None or parsed is None:
        return "UNKNOWN"
    low, high, high_inclusive = parsed
    if low is not None and val < low:
        return "LOW"
    if high is not None and (val > high or (val == high and not high_inclusive)):
        return "HIGH"
    return "NORMAL"
