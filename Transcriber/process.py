# transcribe() rewrites a DNA coding strand as RNA by replacing T with U.


def transcribe(seq):
    if seq is None:
        raise ValueError("Enter a DNA sequence.")
    cleaned = "".join(str(seq).split()).upper()
    if not cleaned:
        raise ValueError("Enter a DNA sequence.")
    invalid = sorted(set(cleaned) - set("ACGT"))
    if invalid:
        raise ValueError("Invalid DNA bases: " + ", ".join(invalid))
    return cleaned.replace("T", "U")
