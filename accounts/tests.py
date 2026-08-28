from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User


class RegisterTests(APITestCase):
    def test_register_success(self):
        url = reverse("auth-register")
        payload = {
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="jane@example.com").exists())
        self.assertNotIn("password", response.data["user"])

    def test_register_password_mismatch(self):
        url = reverse("auth-register")
        payload = {
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "StrongPass123!",
            "password2": "Different123!",
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_duplicate_email(self):
        User.objects.create_user(email="jane@example.com", name="Existing", password="StrongPass123!")
        url = reverse("auth-register")
        payload = {
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="jane@example.com", name="Jane Doe", password="StrongPass123!"
        )

    def test_login_success(self):
        url = reverse("auth-login")
        response = self.client.post(
            url, {"email": "jane@example.com", "password": "StrongPass123!"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_wrong_password(self):
        url = reverse("auth-login")
        response = self.client.post(url, {"email": "jane@example.com", "password": "wrong"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
