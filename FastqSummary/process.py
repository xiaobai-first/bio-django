# Parse FASTQ text and summarize nanopore-style reads.

import gzip
import io

MAX_FASTQ_CHARS = 2_000_000
PHRED_OFFSET = 33
GZIP_MAGIC = b"\x1f\x8b"


def decode_fastq_bytes(raw, filename=""):
    if raw is None:
        raise ValueError("Upload a FASTQ file or paste FASTQ text.")
    if len(raw) > MAX_FASTQ_CHARS:
        raise ValueError("FASTQ input is too large. Limit is 2 MB.")
    named_gzip = str(filename or "").lower().endswith(".gz")
    if raw.startswith(GZIP_MAGIC) or named_gzip:
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(raw)) as handle:
                raw = handle.read(MAX_FASTQ_CHARS + 1)
        except (OSError, EOFError, gzip.BadGzipFile):
            raise ValueError("Could not read gzip FASTQ. The file is not valid gzip.")
        if len(raw) > MAX_FASTQ_CHARS:
            raise ValueError("FASTQ input is too large. Limit is 2 MB.")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("FASTQ file must be UTF-8 text.")


def parse_fastq(text):
    if text is None or not str(text).strip():
        raise ValueError("Paste FASTQ text or upload a FASTQ file.")
    if len(text) > MAX_FASTQ_CHARS:
        raise ValueError("FASTQ input is too large. Limit is 2 MB.")

    lines = str(text).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if not lines:
        raise ValueError("Paste FASTQ text or upload a FASTQ file.")
    if len(lines) % 4 != 0:
        raise ValueError("Malformed FASTQ: each read must have 4 lines.")

    records = []
    for index in range(0, len(lines), 4):
        header, sequence, plus, quality = lines[index : index + 4]
        record_number = (index // 4) + 1
        if not header.startswith("@"):
            raise ValueError(
                f"Malformed FASTQ: record {record_number} header must start with '@'."
            )
        if not plus.startswith("+"):
            raise ValueError(
                f"Malformed FASTQ: record {record_number} separator must start with '+'."
            )
        if not sequence:
            raise ValueError(
                f"Malformed FASTQ: record {record_number} has an empty sequence."
            )
        if len(sequence) != len(quality):
            raise ValueError(
                f"Malformed FASTQ: record {record_number} sequence and quality lengths differ."
            )
        for char in quality:
            code = ord(char)
            if code < 33 or code > 126:
                raise ValueError(
                    f"Malformed FASTQ: record {record_number} has an invalid quality character."
                )
        records.append(
            {
                "header": header,
                "sequence": sequence,
                "plus": plus,
                "quality": quality,
            }
        )
    if not records:
        raise ValueError("No FASTQ records found.")
    return records


def read_mean_quality(quality):
    scores = [ord(char) - PHRED_OFFSET for char in quality]
    return sum(scores) / len(scores)


def summarize_fastq(text):
    records = parse_fastq(text)
    lengths = [len(record["sequence"]) for record in records]
    all_scores = []
    for record in records:
        all_scores.extend(ord(char) - PHRED_OFFSET for char in record["quality"])

    lengths_sorted = sorted(lengths)
    mid = len(lengths_sorted) // 2
    if len(lengths_sorted) % 2:
        median = float(lengths_sorted[mid])
    else:
        median = (lengths_sorted[mid - 1] + lengths_sorted[mid]) / 2.0

    return {
        "read_count": len(records),
        "total_bases": sum(lengths),
        "min_length": min(lengths),
        "max_length": max(lengths),
        "mean_length": sum(lengths) / len(lengths),
        "median_length": median,
        "mean_quality": sum(all_scores) / len(all_scores),
    }
