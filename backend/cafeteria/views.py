from django_filters.rest_framework import DjangoFilterBackend
from django.db.models.deletion import ProtectedError

from rest_framework import viewsets, status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Categoria, Producto

from .serializers import (
    UsuarioSerializer,
    CategoriaSerializer,
    ProductoSerializer,
)

from .permissions import EsEncargadoOLectura


class ApiRootView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        return Response({
            'login': request.build_absolute_uri('/api/auth/login/'),
            'refresh': request.build_absolute_uri('/api/auth/refresh/'),
            'usuario_actual': request.build_absolute_uri('/api/me/'),
            'categorias': request.build_absolute_uri('/api/categorias/'),
            'productos': request.build_absolute_uri('/api/productos/'),
            'pedidos': request.build_absolute_uri('/api/pedidos/'),
        })


# ==========================================
# USUARIO AUTENTICADO
# ==========================================

class UsuarioActualView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = UsuarioSerializer(request.user)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


# ==========================================
# CRUD CATEGORÍAS
# ==========================================

class CategoriaViewSet(viewsets.ModelViewSet):

    queryset = Categoria.objects.all()

    serializer_class = CategoriaSerializer

    permission_classes = [
        IsAuthenticated,
        EsEncargadoOLectura,
    ]

    def destroy(self, request, *args, **kwargs):

        categoria = self.get_object()

        try:
            categoria.delete()

            return Response(
                status=status.HTTP_204_NO_CONTENT
            )

        except ProtectedError:

            return Response(
                {
                    'detail': (
                        'No se puede eliminar la categoría '
                        'porque contiene productos asociados.'
                    )
                },
                status=status.HTTP_409_CONFLICT
            )


# ==========================================
# CRUD PRODUCTOS
# ==========================================

class ProductoViewSet(viewsets.ModelViewSet):

    queryset = Producto.objects.select_related(
        'categoria'
    ).all()

    serializer_class = ProductoSerializer

    permission_classes = [
        IsAuthenticated,
        EsEncargadoOLectura,
    ]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
    ]

    search_fields = [
        'nombre',
        'codigo',
    ]

    filterset_fields = [
        'categoria',
        'disponible',
    ]

    def destroy(self, request, *args, **kwargs):

        producto = self.get_object()

        try:
            producto.delete()

            return Response(
                status=status.HTTP_204_NO_CONTENT
            )

        except ProtectedError:

            return Response(
                {
                    'detail': (
                        'No se puede eliminar el producto '
                        'porque está asociado a un pedido.'
                    )
                },
                status=status.HTTP_409_CONFLICT
            )