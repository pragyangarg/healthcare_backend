from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwner(BasePermission):
    """
    Object-level permission that only allows the user who created an
    object (via its `created_by` field) to view, update or delete it.
    """

    def has_object_permission(self, request, view, obj):
        return obj.created_by_id == request.user.id


class IsOwnerOrReadOnly(BasePermission):
    """
    Any authenticated user may read (GET/HEAD/OPTIONS) an object, but
    only the user who created it (via its `created_by` field) may
    update or delete it.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.created_by_id == request.user.id
