from django.test import TestCase
from django.urls import reverse

from .process import hammingDistance


class HammingProcessTests(TestCase):
    def test_rosalind_sample(self):
        self.assertEqual(
            hammingDistance("GAGCCTACTAACGGGAT", "CATCGTAATGACGGCCT"),
            7,
        )

    def test_lowercase(self):
        self.assertEqual(hammingDistance("aaaa", "aaat"), 1)

    def test_unequal_length_raises(self):
        with self.assertRaises(ValueError):
            hammingDistance("AAA", "AA")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            hammingDistance("", "AA")


class HammingViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("hammingdistance"))
        self.assertEqual(response.status_code, 200)

    def test_post_unequal_does_not_500(self):
        response = self.client.post(
            reverse("hammingdistance"),
            {"post": "AAA", "against": "AA"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "equal length")
