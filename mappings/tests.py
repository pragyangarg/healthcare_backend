from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from doctors.models import Doctor
from mappings.models import PatientDoctorMapping
from patients.models import Patient


class MappingTests(APITestCase):
    def setUp(self):
        self.jane = User.objects.create_user(email="jane@example.com", name="Jane", password="StrongPass123!")
        self.bob = User.objects.create_user(email="bob@example.com", name="Bob", password="StrongPass123!")
        self.patient = Patient.objects.create(
            created_by=self.jane,
            first_name="John",
            last_name="Doe",
            date_of_birth="1990-05-10",
            gender="M",
            phone_number="9876543210",
        )
        self.doctor = Doctor.objects.create(
            created_by=self.bob,
            first_name="Greg",
            last_name="House",
            specialization="Diagnostics",
            email="house@example.com",
            phone_number="5551234567",
            years_of_experience=15,
        )

    def test_assign_doctor_to_own_patient(self):
        self.client.force_authenticate(self.jane)
        response = self.client.post(
            reverse("mapping-list-create"), {"patient": self.patient.id, "doctor": self.doctor.id}
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PatientDoctorMapping.objects.count(), 1)

    def test_cannot_assign_doctor_to_someone_elses_patient(self):
        self.client.force_authenticate(self.bob)
        response = self.client.post(
            reverse("mapping-list-create"), {"patient": self.patient.id, "doctor": self.doctor.id}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_mapping_rejected(self):
        PatientDoctorMapping.objects.create(patient=self.patient, doctor=self.doctor, assigned_by=self.jane)
        self.client.force_authenticate(self.jane)
        response = self.client.post(
            reverse("mapping-list-create"), {"patient": self.patient.id, "doctor": self.doctor.id}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_doctors_for_patient(self):
        PatientDoctorMapping.objects.create(patient=self.patient, doctor=self.doctor, assigned_by=self.jane)
        self.client.force_authenticate(self.jane)
        response = self.client.get(reverse("mapping-detail", args=[self.patient.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_other_user_cannot_see_mappings_for_foreign_patient(self):
        PatientDoctorMapping.objects.create(patient=self.patient, doctor=self.doctor, assigned_by=self.jane)
        self.client.force_authenticate(self.bob)
        response = self.client.get(reverse("mapping-detail", args=[self.patient.id]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_mapping(self):
        mapping = PatientDoctorMapping.objects.create(
            patient=self.patient, doctor=self.doctor, assigned_by=self.jane
        )
        self.client.force_authenticate(self.jane)
        response = self.client.delete(reverse("mapping-detail", args=[mapping.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(PatientDoctorMapping.objects.filter(id=mapping.id).exists())
