from django.utils import timezone
from .servicios_pedidos import avanzar_estado_pedido
from rest_framework.decorators import action
from .servicios_pedidos import cancelar_pedido
from rest_framework import viewsets, status, mixins
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import (
    PermissionDenied,
    ValidationError,
)

from .models import Pedido

from .serializers_pedidos import (
    CrearPedidoSerializer,
    PedidoSerializer,
)


# ==========================================
# GESTIÓN DE PEDIDOS
# ==========================================

class PedidoViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):

    permission_classes = [IsAuthenticated]
        # ======================================
    # CANCELAR PEDIDO
    # ======================================

    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):

        if request.user.is_staff:
            raise PermissionDenied(
                'Solo los clientes pueden cancelar pedidos.'
            )

        pedido = self.get_object()

        pedido = cancelar_pedido(pedido)

        return Response(
            PedidoSerializer(pedido).data,
            status=status.HTTP_200_OK
        )

    # ======================================
    # SELECCIÓN DEL SERIALIZER
    # ======================================

    def get_serializer_class(self):

        if self.action == 'create':
            return CrearPedidoSerializer

        return PedidoSerializer

    # ======================================
    # HISTORIAL Y CONTROL DE ACCESO
    # ======================================

    def get_queryset(self):

        usuario = self.request.user

        pedidos = Pedido.objects.select_related(
            'usuario'
        ).prefetch_related(
            'detalles__producto'
        ).order_by('-fecha', '-id')

        # ENCARGADO
        if usuario.is_staff:

            pedidos = pedidos.filter(
                fecha__date=timezone.localdate()
            )

            # Filtrar por estado
            estado = self.request.query_params.get('estado')

            if estado and self.action == 'list':

                if estado not in Pedido.Estado.values:
                    raise ValidationError({
                        'estado': 'Estado de pedido inválido.'
                    })

                pedidos = pedidos.filter(
                    estado=estado
                )

            return pedidos

        # CLIENTE
        return pedidos.filter(
            usuario=usuario
        )

    # ======================================
    # CREACIÓN DE PEDIDOS
    # ======================================

    def create(self, request):

        if request.user.is_staff:
            raise PermissionDenied(
                'Solo los clientes pueden realizar pedidos.'
            )

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        pedido = serializer.save()

        respuesta = PedidoSerializer(pedido)

        return Response(
            respuesta.data,
            status=status.HTTP_201_CREATED
        )
    # ======================================
    # AVANZAR ESTADO
    # ======================================

    @action(detail=True, methods=['post'])
    def avanzar(self, request, pk=None):

        if not request.user.is_staff:
            raise PermissionDenied(
                'Solo el encargado puede avanzar pedidos.'
            )

        pedido = self.get_object()

        pedido = avanzar_estado_pedido(pedido)

        return Response(
            PedidoSerializer(pedido).data,
            status=status.HTTP_200_OK
        )