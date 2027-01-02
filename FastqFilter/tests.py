import gzip

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .process import filter_fastq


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


class FastqFilterProcessTests(TestCase):
    def test_filter_keeps_long_high_quality_reads(self):
        result = filter_fastq(SAMPLE, 5, 15)
        self.assertEqual(result["input_count"], 3)
        self.assertEqual(result["passed_count"], 2)
        self.assertIn("@read1", result["fastq"])
        self.assertIn("@read3", result["fastq"])
        self.assertNotIn("@read2", result["fastq"])

    def test_filter_none_pass(self):
        result = filter_fastq(SAMPLE, 100, 40)
        self.assertEqual(result["passed_count"], 0)
        self.assertEqual(result["fastq"], "")

    def test_invalid_threshold_raises(self):
        with self.assertRaises(ValueError):
            filter_fastq(SAMPLE, "nope", 10)

    def test_malformed_raises(self):
        with self.assertRaises(ValueError):
            filter_fastq("@r1\nACGT\n+\nII\n", 1, 1)


class FastqFilterViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("fastqfilter"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "FASTQ Filter")

    def test_post_paste(self):
        response = self.client.post(
            reverse("fastqfilter"),
            {"post": SAMPLE, "min_length": "5", "min_quality": "15"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "2 of 3")
        self.assertIn("@read1", response.context["result"]["fastq"])
        self.assertNotIn("@read2", response.context["result"]["fastq"])

    def test_post_upload(self):
        upload = SimpleUploadedFile("reads.fastq", SAMPLE.encode("utf-8"))
        response = self.client.post(
            reverse("fastqfilter"),
            {"fastq_file": upload, "min_length": "5", "min_quality": "15"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "2 of 3")

    def test_post_malformed_does_not_500(self):
        response = self.client.post(
            reverse("fastqfilter"),
            {"post": "bad", "min_length": "5", "min_quality": "10"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Malformed FASTQ")

    def test_gzip_uploads(self):
        payload = gzip.compress(SAMPLE.encode("utf-8"))
        for name in ("reads.fastq.gz", "reads.fq.gz"):
            upload = SimpleUploadedFile(name, payload)
            response = self.client.post(
                reverse("fastqfilter"),
                {"fastq_file": upload, "min_length": "5", "min_quality": "15"},
            )
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "2 of 3")

    def test_bad_gzip_shows_error(self):
        upload = SimpleUploadedFile("reads.fq.gz", b"not gzip at all")
        response = self.client.post(
            reverse("fastqfilter"),
            {"fastq_file": upload, "min_length": "5", "min_quality": "15"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "not valid gzip")
