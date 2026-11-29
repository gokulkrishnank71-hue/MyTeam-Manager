from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import UserProfile


User = get_user_model()


class AccountAuthTests(TestCase):
    def test_sign_up_creates_user_and_profile(self):
        response = self.client.post(reverse("sign_up"), {
            "username": "newmember",
            "email": "newmember@example.com",
            "password": "StrongPass123!",
            "terms": "on",
        })

        self.assertRedirects(response, reverse("sign_in"))
        user = User.objects.get(username="newmember")
        self.assertEqual(user.email, "newmember@example.com")
        self.assertTrue(UserProfile.objects.filter(user=user).exists())

    def test_sign_in_and_sign_out_flow(self):
        User.objects.create_user(
            username="member",
            email="member@example.com",
            password="StrongPass123!",
        )

        response = self.client.post(reverse("sign_in"), {
            "username": "member",
            "password": "StrongPass123!",
        })
        self.assertRedirects(response, reverse("dashboard"))

        response = self.client.get(reverse("sign_out"))
        self.assertRedirects(response, reverse("sign_in"))

    def test_sign_in_rejects_bad_credentials(self):
        response = self.client.post(reverse("sign_in"), {
            "username": "missing",
            "password": "bad",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid username or password.")
