from rest_framework.permissions import BasePermission, SAFE_METHODS


class EsEncargadoOLectura(BasePermission):

    message = 'Solo el encargado puede realizar esta acción.'

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if request.method in SAFE_METHODS:
            return True

        return request.user.is_staff