# consensusSequence() returns the consensus of comma-separated sequences.


BASES = ("A", "C", "G", "T", "U")


def consensusSequence(inputSeqs):
    if inputSeqs is None or not str(inputSeqs).strip():
        raise ValueError("Enter two or more comma-separated sequences of equal length.")

    seqs = []
    for part in str(inputSeqs).split(","):
        cleaned = "".join(part.split()).upper()
        if cleaned:
            seqs.append(cleaned)

    if len(seqs) < 2:
        raise ValueError("Enter two or more comma-separated sequences of equal length.")

    length = len(seqs[0])
    if length == 0 or any(len(seq) != length for seq in seqs):
        raise ValueError("All sequences must have the same length.")

    allowed = set(BASES)
    for seq in seqs:
        invalid = sorted(set(seq) - allowed)
        if invalid:
            raise ValueError("Invalid bases: " + ", ".join(invalid))

    consensus = []
    for i in range(length):
        counts = {base: 0 for base in BASES}
        for seq in seqs:
            counts[seq[i]] += 1
        best = BASES[0]
        for base in BASES[1:]:
            if counts[base] > counts[best]:
                best = base
        consensus.append(best)
    return "".join(consensus)
