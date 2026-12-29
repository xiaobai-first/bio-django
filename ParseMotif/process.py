# parseMotif() returns 1-based start positions of overlapping literal motif matches.


def parseMotif(motif, seq):
    if motif is None or seq is None:
        raise ValueError("Enter a motif and a sequence to search.")
    needle = "".join(str(motif).split()).upper()
    haystack = "".join(str(seq).split()).upper()
    if not needle or not haystack:
        raise ValueError("Enter a motif and a sequence to search.")

    positions = []
    start = 0
    while True:
        index = haystack.find(needle, start)
        if index < 0:
            break
        positions.append(index + 1)
        start = index + 1
    return positions
