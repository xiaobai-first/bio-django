# Nanopore FASTQ quality control using nanoQC plus in-app numeric checks.

import gzip
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_FASTQ_CHARS = 2_000_000
PHRED_OFFSET = 33
DEFAULT_MIN_QUALITY = 7.0
MAX_READ_ROWS = 100
MAX_POSITIONS = 50
NANOQC_TIMEOUT_SECONDS = 20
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
                "name": header[1:].split()[0] if len(header) > 1 else f"read{record_number}",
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


def _median(values):
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return float(ordered[mid])
    return (ordered[mid - 1] + ordered[mid]) / 2.0


def length_bins(lengths):
    edges = [
        (0, 9, "1-9"),
        (10, 49, "10-49"),
        (50, 99, "50-99"),
        (100, 499, "100-499"),
        (500, 999, "500-999"),
        (1000, 4999, "1000-4999"),
        (5000, None, "5000+"),
    ]
    bins = []
    for low, high, label in edges:
        if high is None:
            count = sum(1 for length in lengths if length >= low)
        else:
            count = sum(1 for length in lengths if low <= length <= high)
        if count:
            bins.append({"label": label, "count": count})
    return bins


def quality_by_position(records, max_positions=MAX_POSITIONS):
    max_length = max(len(record["sequence"]) for record in records)
    limit = min(max_length, max_positions)
    rows = []
    for position in range(limit):
        scores = []
        for record in records:
            if position < len(record["quality"]):
                scores.append(ord(record["quality"][position]) - PHRED_OFFSET)
        if not scores:
            continue
        mean_quality = sum(scores) / len(scores)
        rows.append(
            {
                "position": position + 1,
                "coverage": len(scores),
                "mean_quality": mean_quality,
                "bar_width": max(4, min(100, int(round(mean_quality / 40 * 100)))),
            }
        )
    return rows


def run_nanoqc(text, minlen):
    result = {
        "available": False,
        "ran": False,
        "version": "",
        "reads_used": None,
        "minlen": minlen,
        "message": "nanoQC is not installed.",
    }
    try:
        import nanoQC.version as nanoqc_version
    except ImportError:
        return result

    result["available"] = True
    result["version"] = getattr(nanoqc_version, "__version__", "")
    with tempfile.TemporaryDirectory(prefix="nanoqc-") as tmp:
        tmp_path = Path(tmp)
        fastq_path = tmp_path / "reads.fastq"
        outdir = tmp_path / "out"
        fastq_path.write_text(text, encoding="utf-8")
        try:
            completed = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "nanoQC.nanoQC",
                    "-o",
                    str(outdir),
                    "-l",
                    str(minlen),
                    str(fastq_path),
                ],
                check=False,
                capture_output=True,
                text=True,
                timeout=NANOQC_TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired:
            result["message"] = "nanoQC timed out."
            return result
        except OSError:
            result["message"] = "nanoQC could not be started."
            return result

        log_path = outdir / "NanoQC.log"
        log_text = log_path.read_text(encoding="utf-8") if log_path.is_file() else ""
        match = re.search(
            r"Using (\d+) reads with a minimum length of (\d+)bp",
            log_text,
        )
        if completed.returncode == 0 and (outdir / "nanoQC.html").is_file():
            result["ran"] = True
            if match:
                result["reads_used"] = int(match.group(1))
                result["minlen"] = int(match.group(2))
            result["message"] = (
                f"nanoQC {result['version']} finished and wrote a nanopore QC report."
            )
            return result
        if "No reads with a higher length" in log_text:
            result["ran"] = True
            result["reads_used"] = 0
            result["message"] = (
                f"nanoQC {result['version']} ran, but no reads met its minimum length for plots."
            )
            return result
        result["message"] = "nanoQC could not finish on this FASTQ."
        return result


def run_qc(text, min_quality=DEFAULT_MIN_QUALITY):
    min_quality = _as_non_negative_number(min_quality, "Quality cutoff")
    records = parse_fastq(text)
    lengths = [len(record["sequence"]) for record in records]
    all_scores = []
    per_read = []
    failing = []
    for record in records:
        mean_quality = read_mean_quality(record["quality"])
        all_scores.extend(ord(char) - PHRED_OFFSET for char in record["quality"])
        row = {
            "name": record["name"],
            "length": len(record["sequence"]),
            "mean_quality": mean_quality,
            "passed": mean_quality >= min_quality,
        }
        per_read.append(row)
        if not row["passed"]:
            failing.append(row)

    nanoqc_minlen = 4 if max(lengths) < 200 else 200
    nanoqc = run_nanoqc(text, nanoqc_minlen)

    return {
        "read_count": len(records),
        "total_bases": sum(lengths),
        "min_length": min(lengths),
        "max_length": max(lengths),
        "mean_length": sum(lengths) / len(lengths),
        "median_length": _median(lengths),
        "mean_quality": sum(all_scores) / len(all_scores),
        "min_quality": min_quality,
        "failing_count": len(failing),
        "passing_count": len(records) - len(failing),
        "length_bins": length_bins(lengths),
        "quality_by_position": quality_by_position(records),
        "per_read": per_read[:MAX_READ_ROWS],
        "per_read_truncated": len(per_read) > MAX_READ_ROWS,
        "failing_reads": failing[:MAX_READ_ROWS],
        "nanoqc": nanoqc,
    }
