from django.test import TestCase
from django.urls import reverse

from .process import transcribe


class TranscriberProcessTests(TestCase):
    def test_transcribe(self):
        self.assertEqual(transcribe("ATGC"), "AUGC")

    def test_lowercase(self):
        self.assertEqual(transcribe("atgc"), "AUGC")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            transcribe(" ")

    def test_rna_input_raises(self):
        with self.assertRaises(ValueError):
            transcribe("AUGC")


class TranscriberViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("transcriber"))
        self.assertEqual(response.status_code, 200)

    def test_post_valid(self):
        response = self.client.post(reverse("transcriber"), {"post": "atgc"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AUGC")
