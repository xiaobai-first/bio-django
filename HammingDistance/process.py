# hammingDistance() returns the number of positions at which two equal-length strings differ.


def hammingDistance(seqA, seqB):
    if seqA is None or seqB is None:
        raise ValueError("Enter two sequences of equal length.")
    a = "".join(str(seqA).split()).upper()
    b = "".join(str(seqB).split()).upper()
    if not a or not b:
        raise ValueError("Enter two sequences of equal length.")
    if len(a) != len(b):
        raise ValueError("Hamming distance requires two sequences of equal length.")
    return sum(1 for left, right in zip(a, b) if left != right)
