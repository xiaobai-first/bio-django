# translate() converts a DNA or RNA coding sequence into a peptide.

from .codonTable import codonTable


def translate(seq):
    if seq is None:
        raise ValueError("Enter a DNA or RNA coding sequence.")
    sequence = "".join(str(seq).split()).upper().replace("U", "T")
    if not sequence:
        raise ValueError("Enter a DNA or RNA coding sequence.")
    invalid = sorted(set(sequence) - set("ACGT"))
    if invalid:
        raise ValueError("Invalid bases: " + ", ".join(invalid))
    if len(sequence) % 3 != 0:
        raise ValueError("Sequence length must be a multiple of 3.")

    peptide = []
    for i in range(0, len(sequence), 3):
        codon = sequence[i : i + 3]
        amino = codonTable[codon]
        peptide.append(amino)
        if amino == "_stop_":
            break
    return "".join(peptide)
