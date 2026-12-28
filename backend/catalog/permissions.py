from rest_framework.permissions import BasePermission, SAFE_METHODS

class HasEmail(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.email)

class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_staff #True tylko dla admina