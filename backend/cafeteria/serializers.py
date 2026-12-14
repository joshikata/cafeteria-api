from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Categoria, Producto


User = get_user_model()


# ==========================================
# USUARIO
# ==========================================

class UsuarioSerializer(serializers.ModelSerializer):

    rol = serializers.SerializerMethodField()

    class Meta:
        model = User

        fields = [
            'id',
            'username',
            'email',
            'rol',
        ]

        read_only_fields = fields

    def get_rol(self, obj):

        if obj.is_staff:
            return 'encargado'

        return 'cliente'


# ==========================================
# CATEGORÍA
# ==========================================

class CategoriaSerializer(serializers.ModelSerializer):

    class Meta:
        model = Categoria

        fields = [
            'id',
            'nombre',
            'activa',
        ]

        read_only_fields = ['id']


# ==========================================
# PRODUCTO
# ==========================================

class ProductoSerializer(serializers.ModelSerializer):

    categoria_nombre = serializers.CharField(
        source='categoria.nombre',
        read_only=True
    )

    agotado = serializers.SerializerMethodField()

    class Meta:
        model = Producto

        fields = [
            'id',
            'codigo',
            'nombre',
            'descripcion',
            'precio',
            'stock',
            'disponible',
            'agotado',
            'categoria',
            'categoria_nombre',
        ]

        read_only_fields = [
            'id',
            'categoria_nombre',
            'agotado',
        ]

    def get_agotado(self, obj):
        return obj.stock == 0