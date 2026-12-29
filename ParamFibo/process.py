# population() returns rabbit pairs after n generations with k offspring pairs.

MAX_N = 40
MAX_K = 10


def _as_int(value, label):
    text = str(value).strip()
    if text.startswith("+"):
        text = text[1:]
    if not text.isdigit():
        raise ValueError(f"{label} must be an integer.")
    return int(text)


def population(n, k):
    n = _as_int(n, "n")
    k = _as_int(k, "k")
    if n < 1 or n > MAX_N:
        raise ValueError(f"n must be between 1 and {MAX_N}.")
    if k < 1 or k > MAX_K:
        raise ValueError(f"k must be between 1 and {MAX_K}.")
    if n <= 2:
        return 1

    prev2, prev1 = 1, 1
    for _ in range(3, n + 1):
        prev2, prev1 = prev1, prev1 + k * prev2
    return prev1
