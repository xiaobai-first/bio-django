import gzip

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .process import parse_fastq, run_qc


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


class NanoQCProcessTests(TestCase):
    def test_qc_metrics(self):
        result = run_qc(SAMPLE, 7)
        self.assertEqual(result["read_count"], 3)
        self.assertEqual(result["total_bases"], 18)
        self.assertEqual(result["min_length"], 2)
        self.assertEqual(result["max_length"], 8)
        self.assertAlmostEqual(result["mean_quality"], 480 / 18)
        self.assertEqual(result["failing_count"], 1)
        self.assertEqual(result["failing_reads"][0]["name"], "read2")
        self.assertEqual(result["quality_by_position"][0]["position"], 1)
        self.assertTrue(result["nanoqc"]["available"])
        self.assertTrue(result["nanoqc"]["ran"])
        self.assertEqual(result["nanoqc"]["reads_used"], 2)

    def test_invalid_cutoff_raises(self):
        with self.assertRaises(ValueError):
            run_qc(SAMPLE, "nope")

    def test_malformed_raises(self):
        with self.assertRaises(ValueError):
            parse_fastq("@r1\nACGT\n+\nII\n")


class NanoQCViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("nanoqc"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "NanoQC")

    def test_post_paste(self):
        response = self.client.post(
            reverse("nanoqc"),
            {"post": SAMPLE, "min_quality": "7"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Read count: 3")
        self.assertContains(response, "Reads failing cutoff: 1")
        self.assertContains(response, "read2")
        self.assertContains(response, "nanoQC")

    def test_post_upload(self):
        upload = SimpleUploadedFile("reads.fastq", SAMPLE.encode("utf-8"))
        response = self.client.post(
            reverse("nanoqc"),
            {"fastq_file": upload, "min_quality": "7"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Read count: 3")

    def test_post_malformed_does_not_500(self):
        response = self.client.post(
            reverse("nanoqc"),
            {"post": "bad", "min_quality": "7"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Malformed FASTQ")

    def test_gzip_upload(self):
        upload = SimpleUploadedFile("reads.fastq.gz", gzip.compress(SAMPLE.encode("utf-8")))
        response = self.client.post(
            reverse("nanoqc"),
            {"fastq_file": upload, "min_quality": "7"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Read count: 3")

    def test_bad_gzip_shows_error(self):
        upload = SimpleUploadedFile("reads.fastq.gz", b"\x1f\x8bbroken")
        response = self.client.post(
            reverse("nanoqc"),
            {"fastq_file": upload, "min_quality": "7"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "not valid gzip")
