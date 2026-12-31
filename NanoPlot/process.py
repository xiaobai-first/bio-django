# Run NanoPlot on validated FASTQ and collect summary stats plus key plots.

import base64
import gzip
import io
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_FASTQ_CHARS = 2_000_000
NANOPLOT_TIMEOUT_SECONDS = 45
KEY_PLOTS = [
    ("LengthvsQualityScatterPlot_dot.png", "Read length versus quality"),
    ("Non_weightedHistogramReadlength.png", "Read length histogram"),
    ("WeightedHistogramReadlength.png", "Read length histogram weighted by bases"),
    ("Yield_By_Length.png", "Yield by read length"),
]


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
        records.append({"header": header, "sequence": sequence, "quality": quality})
    if not records:
        raise ValueError("No FASTQ records found.")
    return records


def parse_nanostats(text):
    stats = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.endswith(":"):
            continue
        if ":" in line:
            label, value = line.split(":", 1)
            stats.append({"label": label.strip(), "value": value.strip()})
        else:
            parts = line.split()
            if len(parts) >= 2:
                stats.append({"label": parts[0], "value": " ".join(parts[1:])})
    return stats


def _png_data_uri(path):
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def run_nanoplot(text):
    parse_fastq(text)
    try:
        import nanoplot
    except ImportError as exc:
        raise ValueError("NanoPlot is not installed.") from exc

    version = getattr(nanoplot, "__version__", "")
    if not version:
        try:
            from nanoplot.version import __version__ as version
        except Exception:
            version = "1.48.0"

    with tempfile.TemporaryDirectory(prefix="nanoplot-") as tmp:
        tmp_path = Path(tmp)
        fastq_path = tmp_path / "reads.fastq"
        outdir = tmp_path / "out"
        fastq_path.write_text(text, encoding="utf-8")
        try:
            completed = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "nanoplot.NanoPlot",
                    "--fastq",
                    str(fastq_path),
                    "-o",
                    str(outdir),
                    "-f",
                    "png",
                    "--plots",
                    "dot",
                    "--N50",
                    "-t",
                    "1",
                ],
                check=False,
                capture_output=True,
                text=True,
                timeout=NANOPLOT_TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired as exc:
            raise ValueError("NanoPlot timed out.") from exc
        except OSError as exc:
            raise ValueError("NanoPlot could not be started.") from exc

        stats_path = outdir / "NanoStats.txt"
        if completed.returncode != 0 or not stats_path.is_file():
            raise ValueError("NanoPlot could not finish on this FASTQ.")

        plots = []
        for filename, title in KEY_PLOTS:
            plot_path = outdir / filename
            if plot_path.is_file():
                plots.append(
                    {
                        "title": title,
                        "src": _png_data_uri(plot_path),
                    }
                )
        if not plots:
            raise ValueError("NanoPlot finished without plot images.")

        stats_text = stats_path.read_text(encoding="utf-8")
        return {
            "ran": True,
            "version": version,
            "message": f"NanoPlot {version} finished and wrote summary statistics and plots.",
            "stats": parse_nanostats(stats_text),
            "stats_text": stats_text.strip(),
            "plots": plots,
        }
