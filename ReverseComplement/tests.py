from django.test import TestCase
from django.urls import reverse

from .process import reverseComplement


class ReverseComplementProcessTests(TestCase):
    def test_dna(self):
        self.assertEqual(reverseComplement("ATGC"), "GCAT")

    def test_lowercase_and_whitespace(self):
        self.assertEqual(reverseComplement("at gc\n"), "GCAT")

    def test_rna(self):
        self.assertEqual(reverseComplement("AUGC"), "GCAU")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            reverseComplement("   ")

    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            reverseComplement("ATBX")


class ReverseComplementViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("reversecomplement"))
        self.assertEqual(response.status_code, 200)

    def test_post_valid(self):
        response = self.client.post(reverse("reversecomplement"), {"post": "atgc"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "GCAT")

    def test_post_invalid_does_not_500(self):
        response = self.client.post(reverse("reversecomplement"), {"post": "xyz"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid bases")
