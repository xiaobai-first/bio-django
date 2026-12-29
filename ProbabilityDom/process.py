# probabilityDom() returns the probability that offspring of a random mating pair
# show the dominant phenotype (Rosalind IPRB / Mendelian inheritance).


def _as_count(value, label):
    try:
        number = float(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a non-negative number.")
    if number < 0:
        raise ValueError(f"{label} must be a non-negative number.")
    return number


def probabilityDom(k, m, n):
    k = _as_count(k, "k")
    m = _as_count(m, "m")
    n = _as_count(n, "n")
    pop = k + m + n
    if pop < 2:
        raise ValueError("The population must contain at least two organisms.")

    # Probability the offspring is homozygous recessive.
    both_recessive = (n / pop) * ((n - 1) / (pop - 1))
    recessive_and_het = 2 * (n / pop) * (m / (pop - 1)) * 0.5
    both_het = (m / pop) * ((m - 1) / (pop - 1)) * 0.25
    return 1.0 - (both_recessive + recessive_and_het + both_het)
