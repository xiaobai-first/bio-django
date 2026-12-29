from django.test import TestCase
from django.urls import reverse

from .process import translate


class TranslatorProcessTests(TestCase):
    def test_dna(self):
        self.assertEqual(translate("ATGTTT"), "MF")

    def test_rna_and_lowercase(self):
        self.assertEqual(translate("auguuu"), "MF")

    def test_stops_at_stop_codon(self):
        self.assertEqual(translate("ATGTAAGGG"), "M_stop_")

    def test_incomplete_codon_raises(self):
        with self.assertRaises(ValueError):
            translate("ATGTT")

    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            translate("ATGNNN")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            translate("")


class TranslatorViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("translator"))
        self.assertEqual(response.status_code, 200)

    def test_post_invalid_does_not_500(self):
        response = self.client.post(reverse("translator"), {"post": "ATG"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "M")
