# Filter FASTQ reads by minimum length and mean Phred quality.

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


def _as_non_negative_number(value, label):
    try:
        number = float(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a non-negative number.")
    if number < 0:
        raise ValueError(f"{label} must be a non-negative number.")
    return number


def read_mean_quality(quality):
    scores = [ord(char) - PHRED_OFFSET for char in quality]
    return sum(scores) / len(scores)


def format_fastq(records):
    blocks = []
    for record in records:
        blocks.append(
            "\n".join(
                [record["header"], record["sequence"], record["plus"], record["quality"]]
            )
        )
    if not blocks:
        return ""
    return "\n".join(blocks) + "\n"


def filter_fastq(text, min_length, min_quality):
    min_length = _as_non_negative_number(min_length, "Minimum length")
    min_quality = _as_non_negative_number(min_quality, "Minimum mean quality")
    records = parse_fastq(text)
    kept = []
    for record in records:
        length_ok = len(record["sequence"]) >= min_length
        quality_ok = read_mean_quality(record["quality"]) >= min_quality
        if length_ok and quality_ok:
            kept.append(record)
    return {
        "input_count": len(records),
        "passed_count": len(kept),
        "fastq": format_fastq(kept),
    }
