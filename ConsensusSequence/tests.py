from django.test import TestCase
from django.urls import reverse

from .process import consensusSequence


ROSALIND = (
    "ATCCAGCT,GGGCAACT,ATGGATCT,AAGCAACC,TTGGAACT,ATGCCATT,ATGGCACT"
)


class ConsensusProcessTests(TestCase):
    def test_rosalind_sample(self):
        self.assertEqual(consensusSequence(ROSALIND), "ATGCAACT")

    def test_lowercase(self):
        self.assertEqual(consensusSequence("atcc,atcc,atcc"), "ATCC")

    def test_unknown_base_raises(self):
        with self.assertRaises(ValueError):
            consensusSequence("ATCN,ATCN")

    def test_unequal_length_raises(self):
        with self.assertRaises(ValueError):
            consensusSequence("ATCC,AT")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            consensusSequence("  ")


class ConsensusViewTests(TestCase):
    def test_get(self):
        response = self.client.get(reverse("consensussequence"))
        self.assertEqual(response.status_code, 200)

    def test_post_lowercase(self):
        response = self.client.post(
            reverse("consensussequence"), {"post": "atcc,atcc"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ATCC")
