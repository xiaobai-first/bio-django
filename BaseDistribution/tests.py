from django.test import TestCase
from django.urls import reverse

from .process import baseDistribution


class BaseDistributionProcessTests(TestCase):
    def test_counts(self):
        self.assertEqual(baseDistribution("AATTCCGG"), [2, 2, 2, 2])

    def test_lowercase_and_rna(self):
        self.assertEqual(baseDistribution("augc"), [1, 1, 1, 1])

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            baseDistribution("")

    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            baseDistribution("ACGTX")


class BaseDistributionViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("basedistribution"))
        self.assertEqual(response.status_code, 200)

    def test_post_invalid_does_not_500(self):
        response = self.client.post(reverse("basedistribution"), {"post": "xxxx"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid bases")
