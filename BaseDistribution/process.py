# baseDistribution() returns [A, T/U, C, G] counts for a DNA or RNA sequence.


def baseDistribution(seq):
    if seq is None:
        raise ValueError("Enter a DNA or RNA sequence.")
    cleaned = "".join(str(seq).split()).upper()
    if not cleaned:
        raise ValueError("Enter a DNA or RNA sequence.")
    invalid = sorted(set(cleaned) - set("ACGTU"))
    if invalid:
        raise ValueError("Invalid bases: " + ", ".join(invalid))

    counts = {"A": 0, "T": 0, "C": 0, "G": 0}
    for char in cleaned:
        if char == "U":
            counts["T"] += 1
        else:
            counts[char] += 1
    return [counts["A"], counts["T"], counts["C"], counts["G"]]
