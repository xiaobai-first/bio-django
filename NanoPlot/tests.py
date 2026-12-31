import gzip

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .process import parse_fastq, parse_nanostats, run_nanoplot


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
@read4
ACGTACGTACGTACGTACGTACGTACGTACGT
+
IIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII
"""


class NanoPlotProcessTests(TestCase):
    def test_run_nanoplot_stats_and_plots(self):
        result = run_nanoplot(SAMPLE)
        self.assertTrue(result["ran"])
        self.assertIn("Number of reads", result["stats_text"])
        self.assertGreaterEqual(len(result["plots"]), 1)
        self.assertTrue(result["plots"][0]["src"].startswith("data:image/png;base64,"))

    def test_parse_nanostats(self):
        rows = parse_nanostats("General summary:\nNumber of reads:               4.0\n")
        self.assertEqual(rows[0]["label"], "Number of reads")
        self.assertEqual(rows[0]["value"], "4.0")

    def test_malformed_raises(self):
        with self.assertRaises(ValueError):
            parse_fastq("@r1\nACGT\n+\nII\n")


class NanoPlotViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("nanoplot"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "NanoPlot")

    def test_post_paste(self):
        response = self.client.post(reverse("nanoplot"), {"post": SAMPLE})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "NanoPlot")
        self.assertContains(response, "Number of reads")
        self.assertContains(response, "data:image/png;base64,")

    def test_post_upload(self):
        upload = SimpleUploadedFile("reads.fastq", SAMPLE.encode("utf-8"))
        response = self.client.post(reverse("nanoplot"), {"fastq_file": upload})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Number of reads")

    def test_post_malformed_does_not_500(self):
        response = self.client.post(reverse("nanoplot"), {"post": "bad"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Malformed FASTQ")

    def test_gzip_upload(self):
        upload = SimpleUploadedFile("reads.fq.gz", gzip.compress(SAMPLE.encode("utf-8")))
        response = self.client.post(reverse("nanoplot"), {"fastq_file": upload})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Number of reads")

    def test_bad_gzip_shows_error(self):
        upload = SimpleUploadedFile("reads.fastq.gz", b"plain text pretending to be gzip")
        response = self.client.post(reverse("nanoplot"), {"fastq_file": upload})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "not valid gzip")
