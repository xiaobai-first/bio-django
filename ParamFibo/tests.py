from django.test import TestCase
from django.urls import reverse

from .process import population


class ParamFiboProcessTests(TestCase):
    def test_rosalind_sample(self):
        self.assertEqual(population(5, 3), 19)

    def test_base_cases(self):
        self.assertEqual(population(1, 3), 1)
        self.assertEqual(population(2, 3), 1)

    def test_bound_raises(self):
        with self.assertRaises(ValueError):
            population(41, 3)

    def test_non_integer_raises(self):
        with self.assertRaises(ValueError):
            population("5.5", 3)

    def test_zero_raises(self):
        with self.assertRaises(ValueError):
            population(0, 3)


class ParamFiboViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("paramfibo"))
        self.assertEqual(response.status_code, 200)

    def test_post_valid(self):
        response = self.client.post(
            reverse("paramfibo"), {"post": "5", "against": "3"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "19")

    def test_post_invalid_does_not_500(self):
        response = self.client.post(
            reverse("paramfibo"), {"post": "1000", "against": "3"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "n must be between")
