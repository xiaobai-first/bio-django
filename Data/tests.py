from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import DNASeq


class SequenceStoreTests(TestCase):
    def test_listing_is_public(self):
        response = self.client.get(reverse("db"))
        self.assertEqual(response.status_code, 200)

    def test_upload_requires_login(self):
        response = self.client.get(reverse("dnaupload"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response["Location"])

        post = self.client.post(
            reverse("dnaupload"),
            {"name": "example", "sequence": "ATGC"},
        )
        self.assertEqual(post.status_code, 302)
        self.assertEqual(DNASeq.objects.count(), 0)

    def test_authenticated_upload(self):
        User.objects.create_user("teacher", password="pass-word-1")
        self.client.login(username="teacher", password="pass-word-1")
        response = self.client.post(
            reverse("dnaupload"),
            {"name": "example", "sequence": "ATGC"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(DNASeq.objects.count(), 1)
        listing = self.client.get(reverse("db"))
        self.assertContains(listing, "example")
        self.assertContains(listing, "ATGC")
