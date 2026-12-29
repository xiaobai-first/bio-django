from django.test import TestCase
from django.urls import reverse

from .process import computeGC


class ComputeGCProcessTests(TestCase):
    def test_half(self):
        self.assertEqual(computeGC("ATGC"), 0.5)

    def test_lowercase(self):
        self.assertEqual(computeGC("ggcc"), 1.0)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            computeGC("")

    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            computeGC("ATGC!")


class ComputeGCViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("computegc"))
        self.assertEqual(response.status_code, 200)

    def test_post_invalid_does_not_500(self):
        response = self.client.post(reverse("computegc"), {"post": ""})
        self.assertEqual(response.status_code, 200)
