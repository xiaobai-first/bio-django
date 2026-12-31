from django.test import TestCase
from django.urls import reverse


class HomePageTests(TestCase):
    def test_index_ok(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bioinformatics Toolbelt")

    def test_about_ok(self):
        response = self.client.get(reverse("about"))
        self.assertEqual(response.status_code, 200)

    def test_contact_ok(self):
        response = self.client.get(reverse("contact"))
        self.assertEqual(response.status_code, 200)

    def test_apps_menu_includes_fastq_tools(self):
        response = self.client.get(reverse("index"))
        self.assertContains(response, "/fastqsummary")
        self.assertContains(response, "/fastqfilter")
        self.assertContains(response, "/nanoqc")
        self.assertContains(response, "/nanoplot")

    def test_theme_control_is_on_shared_pages(self):
        for name in ("index", "nanoplot", "nanoqc", "reversecomplement"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'data-theme-choice="paper"')
            self.assertContains(response, 'id="theme-accent"')
            self.assertContains(response, "hello/js/theme.js")

    def test_published_host_is_allowed(self):
        response = self.client.get(
            reverse("index"),
            HTTP_HOST="bioinformatics-toolbelt.apps.grok.bot",
        )
        self.assertEqual(response.status_code, 200)

    def test_provider_host_is_allowed(self):
        response = self.client.get(
            reverse("index"),
            HTTP_HOST="bioinformatics-toolbelt.vercel.app",
        )
        self.assertEqual(response.status_code, 200)

    def test_unknown_host_is_rejected(self):
        response = self.client.get(reverse("index"), HTTP_HOST="evil.example")
        self.assertEqual(response.status_code, 400)

    def test_public_origin_is_trusted_when_host_is_the_provider(self):
        client = self.client_class(enforce_csrf_checks=True)
        host = "bioinformatics-toolbelt.vercel.app"
        login = client.get(reverse("login"), HTTP_HOST=host, secure=True)
        self.assertEqual(login.status_code, 200)
        response = client.post(
            reverse("login"),
            {
                "username": "nobody",
                "password": "wrong",
                "csrfmiddlewaretoken": login.cookies["csrftoken"].value,
            },
            HTTP_HOST=host,
            HTTP_ORIGIN="https://bioinformatics-toolbelt.apps.grok.bot",
            secure=True,
        )
        self.assertNotEqual(response.status_code, 403)
        self.assertNotEqual(response.status_code, 400)
