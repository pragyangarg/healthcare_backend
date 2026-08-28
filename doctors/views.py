from rest_framework import generics, permissions

from core.pagination import StandardResultsSetPagination
from core.permissions import IsOwnerOrReadOnly

from .models import Doctor
from .serializers import DoctorSerializer


class DoctorListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/doctors/  - all doctors
    POST /api/doctors/  - add a new doctor (authenticated users only)
    """

    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filterset_fields = ["specialization"]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/doctors/<id>/  - a specific doctor
    PUT    /api/doctors/<id>/  - update doctor details (creator only)
    DELETE /api/doctors/<id>/  - delete a doctor record (creator only)
    """

    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    # Any authenticated user can view a doctor's details; only the
    # user who added the record can edit or remove it.
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
