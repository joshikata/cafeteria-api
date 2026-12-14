from django.contrib.auth import get_user_model
from rest_framework import serializers


User = get_user_model()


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