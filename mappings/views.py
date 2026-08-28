from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from patients.models import Patient

from .models import PatientDoctorMapping
from .serializers import PatientDoctorMappingSerializer


class MappingListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/mappings/  - all patient-doctor mappings for the caller's own patients
    POST /api/mappings/  - assign a doctor to a patient
    """

    serializer_class = PatientDoctorMappingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PatientDoctorMapping.objects.filter(
            patient__created_by=self.request.user
        ).select_related("patient", "doctor")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)


class PatientMappingDetailView(APIView):
    """
    This single route serves the two remaining mapping endpoints from the
    spec, which both take the shape ``/api/mappings/<id>/``:

    GET    /api/mappings/<patient_id>/  - all doctors assigned to that patient
    DELETE /api/mappings/<id>/          - remove a specific mapping by its own id
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, id):
        patient = get_object_or_404(Patient, pk=id, created_by=request.user)
        mappings = PatientDoctorMapping.objects.filter(patient=patient).select_related(
            "patient", "doctor"
        )
        serializer = PatientDoctorMappingSerializer(mappings, many=True)
        return Response(serializer.data)

    def delete(self, request, id):
        mapping = get_object_or_404(
            PatientDoctorMapping, pk=id, patient__created_by=request.user
        )
        mapping.delete()
        return Response({"success": True, "message": "Mapping removed."}, status=status.HTTP_200_OK)
