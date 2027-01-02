import gzip

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .process import decode_fastq_bytes, parse_fastq, summarize_fastq


SAMPLE = """@read1
ACGTACGT
+
IIIIIIII
@read2
GG
+
!!
@read3
TTTTAAAA
+
55555555
"""


class FastqSummaryProcessTests(TestCase):
    def test_summary_stats(self):
        result = summarize_fastq(SAMPLE)
        self.assertEqual(result["read_count"], 3)
        self.assertEqual(result["total_bases"], 18)
        self.assertEqual(result["min_length"], 2)
        self.assertEqual(result["max_length"], 8)
        self.assertAlmostEqual(result["mean_length"], 6.0)
        self.assertAlmostEqual(result["median_length"], 8.0)
        self.assertAlmostEqual(result["mean_quality"], 480 / 18)

    def test_malformed_missing_plus(self):
        with self.assertRaises(ValueError):
            parse_fastq("@r1\nACGT\nIIII\n")

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            parse_fastq("@r1\nACGT\n+\nIII\n")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            summarize_fastq("  ")


class FastqSummaryViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("fastqsummary"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "FASTQ Summary")

    def test_post_paste(self):
        response = self.client.post(reverse("fastqsummary"), {"post": SAMPLE})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Read count: 3")
        self.assertContains(response, "Total bases: 18")

    def test_post_upload(self):
        upload = SimpleUploadedFile("reads.fastq", SAMPLE.encode("utf-8"))
        response = self.client.post(reverse("fastqsummary"), {"fastq_file": upload})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Read count: 3")

    def test_post_malformed_does_not_500(self):
        response = self.client.post(reverse("fastqsummary"), {"post": "not a fastq"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Malformed FASTQ")

    def test_gzip_uploads(self):
        payload = gzip.compress(SAMPLE.encode("utf-8"))
        for name in ("reads.fastq.gz", "reads.fq.gz", "reads.gz"):
            upload = SimpleUploadedFile(name, payload)
            response = self.client.post(reverse("fastqsummary"), {"fastq_file": upload})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "Read count: 3")

    def test_bad_gzip_shows_error(self):
        upload = SimpleUploadedFile("reads.fastq.gz", b"\x1f\x8bnot-gzip")
        response = self.client.post(reverse("fastqsummary"), {"fastq_file": upload})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "not valid gzip")

    def test_decode_plain_and_gzip(self):
        self.assertIn("@read1", decode_fastq_bytes(SAMPLE.encode("utf-8"), "reads.fastq"))
        packed = gzip.compress(SAMPLE.encode("utf-8"))
        self.assertIn("@read1", decode_fastq_bytes(packed, "reads.fastq.gz"))
