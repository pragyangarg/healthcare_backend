from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from doctors.models import Doctor


class DoctorTests(APITestCase):
    def setUp(self):
        self.jane = User.objects.create_user(email="jane@example.com", name="Jane", password="StrongPass123!")
        self.bob = User.objects.create_user(email="bob@example.com", name="Bob", password="StrongPass123!")
        self.doctor_payload = {
            "first_name": "Greg",
            "last_name": "House",
            "specialization": "Diagnostics",
            "email": "house@example.com",
            "phone_number": "5551234567",
            "years_of_experience": 15,
        }

    def test_create_doctor_requires_auth(self):
        url = reverse("doctor-list-create")
        response = self.client.post(url, self.doctor_payload)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_all_authenticated_users_see_all_doctors(self):
        Doctor.objects.create(created_by=self.bob, **self.doctor_payload)
        self.client.force_authenticate(self.jane)
        response = self.client.get(reverse("doctor-list-create"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_duplicate_email_rejected(self):
        Doctor.objects.create(created_by=self.bob, **self.doctor_payload)
        self.client.force_authenticate(self.jane)
        response = self.client.post(reverse("doctor-list-create"), self.doctor_payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_owner_can_edit_or_delete(self):
        doctor = Doctor.objects.create(created_by=self.bob, **self.doctor_payload)
        url = reverse("doctor-detail", args=[doctor.id])

        self.client.force_authenticate(self.jane)
        response = self.client.put(url, dict(self.doctor_payload, years_of_experience=20))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.bob)
        response = self.client.put(url, dict(self.doctor_payload, years_of_experience=20))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["years_of_experience"], 20)
