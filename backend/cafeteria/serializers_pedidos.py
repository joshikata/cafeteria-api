from rest_framework import serializers

from .models import Pedido, DetallePedido
from .servicios_pedidos import crear_pedido


# ==========================================
# PRODUCTOS RECIBIDOS EN EL PEDIDO
# ==========================================

class ItemPedidoSerializer(serializers.Serializer):

    producto = serializers.IntegerField(
        min_value=1
    )

    cantidad = serializers.IntegerField(
        min_value=1,
        max_value=10
    )


# ==========================================
# CREACIÓN DEL PEDIDO
# ==========================================

class CrearPedidoSerializer(serializers.Serializer):

    hora_retiro = serializers.TimeField(
        input_formats=['%H:%M', '%H:%M:%S']
    )

    observacion = serializers.CharField(
        required=False,
        allow_blank=True,
        default='',
        max_length=500
    )

    productos = ItemPedidoSerializer(
        many=True,
        allow_empty=False
    )

    def create(self, validated_data):

        usuario = self.context['request'].user

        return crear_pedido(
            usuario=usuario,
            hora_retiro=validated_data['hora_retiro'],
            observacion=validated_data.get('observacion', ''),
            productos=validated_data['productos']
        )


# ==========================================
# DETALLE DEL PEDIDO
# ==========================================

class DetallePedidoSerializer(serializers.ModelSerializer):

    producto_nombre = serializers.CharField(
        source='producto.nombre',
        read_only=True
    )

    subtotal = serializers.IntegerField(
        read_only=True
    )

    class Meta:

        model = DetallePedido

        fields = [
            'id',
            'producto',
            'producto_nombre',
            'cantidad',
            'precio_unitario',
            'subtotal',
        ]


# ==========================================
# CONSULTA DEL PEDIDO
# ==========================================

class PedidoSerializer(serializers.ModelSerializer):

    cliente = serializers.CharField(
        source='usuario.username',
        read_only=True
    )

    estado_nombre = serializers.CharField(
        source='get_estado_display',
        read_only=True
    )

    detalles = DetallePedidoSerializer(
        many=True,
        read_only=True
    )

    class Meta:

        model = Pedido

        fields = [
            'id',
            'cliente',
            'fecha',
            'hora_retiro',
            'observacion',
            'estado',
            'estado_nombre',
            'total',
            'detalles',
        ]

        read_only_fields = fields