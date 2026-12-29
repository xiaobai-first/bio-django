# computeGC() returns GC content as a fraction between 0 and 1.


def computeGC(seq):
    if seq is None:
        raise ValueError("Enter a DNA or RNA sequence.")
    cleaned = "".join(str(seq).split()).upper()
    if not cleaned:
        raise ValueError("Enter a DNA or RNA sequence.")
    invalid = sorted(set(cleaned) - set("ACGTU"))
    if invalid:
        raise ValueError("Invalid bases: " + ", ".join(invalid))
    gc = sum(1 for char in cleaned if char in "GC")
    return gc / len(cleaned)
