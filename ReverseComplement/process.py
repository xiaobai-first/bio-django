# reverseComplement() returns the reverse complement of a DNA or RNA sequence.

DNA_COMPLEMENT = str.maketrans("ACGT", "TGCA")
RNA_COMPLEMENT = str.maketrans("ACGU", "UGCA")


def _clean_sequence(raw):
    if raw is None:
        raise ValueError("Enter a DNA or RNA sequence.")
    seq = "".join(str(raw).split()).upper()
    if not seq:
        raise ValueError("Enter a DNA or RNA sequence.")
    return seq


def reverseComplement(stringInput):
    seq = _clean_sequence(stringInput)
    has_t = "T" in seq
    has_u = "U" in seq
    if has_t and has_u:
        raise ValueError("Sequence cannot mix DNA (T) and RNA (U) bases.")
    alphabet = set("ACGU") if has_u else set("ACGT")
    invalid = sorted(set(seq) - alphabet)
    if invalid:
        raise ValueError("Invalid bases: " + ", ".join(invalid))
    table = RNA_COMPLEMENT if has_u else DNA_COMPLEMENT
    return seq.translate(table)[::-1]
