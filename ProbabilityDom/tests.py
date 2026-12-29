from django.test import TestCase
from django.urls import reverse

from .process import probabilityDom


class ProbabilityDomProcessTests(TestCase):
    def test_rosalind_sample(self):
        self.assertAlmostEqual(probabilityDom(2, 2, 2), 0.78333, places=5)

    def test_all_dominant(self):
        self.assertEqual(probabilityDom(4, 0, 0), 1.0)

    def test_too_small_population_raises(self):
        with self.assertRaises(ValueError):
            probabilityDom(0, 0, 0)

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            probabilityDom(-1, 2, 2)

    def test_non_numeric_raises(self):
        with self.assertRaises(ValueError):
            probabilityDom("a", 2, 2)


class ProbabilityDomViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("probabilitydom"))
        self.assertEqual(response.status_code, 200)

    def test_post_sample(self):
        response = self.client.post(
            reverse("probabilitydom"), {"k": "2", "m": "2", "n": "2"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "0.78333")

    def test_post_invalid_does_not_500(self):
        response = self.client.post(
            reverse("probabilitydom"), {"k": "0", "m": "0", "n": "0"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "at least two")
