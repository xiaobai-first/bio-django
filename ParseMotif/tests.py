from django.test import TestCase
from django.urls import reverse

from .process import parseMotif


class ParseMotifProcessTests(TestCase):
    def test_rosalind_overlapping_one_based(self):
        self.assertEqual(
            parseMotif("ATAT", "GATATATGCATATACTT"),
            [2, 4, 10],
        )

    def test_literal_not_regex(self):
        self.assertEqual(parseMotif(".", "ATGC"), [])
        self.assertEqual(parseMotif("A.G", "A.G"), [1])

    def test_lowercase(self):
        self.assertEqual(parseMotif("atat", "gatatatgcatatactt"), [2, 4, 10])

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            parseMotif("", "ATGC")


class ParseMotifViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("parsemotif"))
        self.assertEqual(response.status_code, 200)

    def test_post_regex_metacharacters_are_literal(self):
        response = self.client.post(
            reverse("parsemotif"),
            {"post": "(", "against": "ATGC"},
        )
        self.assertEqual(response.status_code, 200)
