from rest_framework import generics, permissions

from core.pagination import StandardResultsSetPagination
from core.permissions import IsOwner

from .models import Patient
from .serializers import PatientSerializer


class PatientListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/patients/  - patients created by the authenticated user
    POST /api/patients/  - add a new patient
    """

    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/patients/<id>/  - a specific patient
    PUT    /api/patients/<id>/  - update patient details
    DELETE /api/patients/<id>/  - delete a patient record
    """

    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        # Scoping the queryset to the requester means a patient that
        # belongs to someone else 404s instead of 403ing, which avoids
        # leaking whether a given patient id exists at all.
        return Patient.objects.filter(created_by=self.request.user)
