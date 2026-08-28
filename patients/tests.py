from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from patients.models import Patient


class PatientTests(APITestCase):
    def setUp(self):
        self.jane = User.objects.create_user(email="jane@example.com", name="Jane", password="StrongPass123!")
        self.bob = User.objects.create_user(email="bob@example.com", name="Bob", password="StrongPass123!")
        self.patient_payload = {
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1990-05-10",
            "gender": "M",
            "phone_number": "9876543210",
            "address": "221B Baker St",
            "medical_history": "Asthma",
        }

    def test_create_patient_requires_auth(self):
        url = reverse("patient-list-create")
        response = self.client.post(url, self.patient_payload)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_and_list_patient_scoped_to_owner(self):
        self.client.force_authenticate(self.jane)
        url = reverse("patient-list-create")
        response = self.client.post(url, self.patient_payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.client.force_authenticate(self.bob)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)

        self.client.force_authenticate(self.jane)
        response = self.client.get(url)
        self.assertEqual(response.data["count"], 1)

    def test_future_date_of_birth_rejected(self):
        self.client.force_authenticate(self.jane)
        url = reverse("patient-list-create")
        payload = dict(self.patient_payload, date_of_birth="2099-01-01")
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_other_user_cannot_view_or_edit_patient(self):
        patient = Patient.objects.create(created_by=self.jane, **self.patient_payload)
        self.client.force_authenticate(self.bob)
        url = reverse("patient-detail", args=[patient.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_owner_can_update_and_delete(self):
        patient = Patient.objects.create(created_by=self.jane, **self.patient_payload)
        self.client.force_authenticate(self.jane)
        url = reverse("patient-detail", args=[patient.id])

        response = self.client.put(url, dict(self.patient_payload, first_name="Jonathan"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["first_name"], "Jonathan")

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Patient.objects.filter(id=patient.id).exists())
