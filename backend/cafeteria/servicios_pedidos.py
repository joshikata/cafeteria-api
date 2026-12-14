from datetime import datetime, time, timedelta

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from rest_framework.exceptions import ValidationError

from .models import Producto, Pedido, DetallePedido


# ==========================================
# VALIDAR HORARIO DE RETIRO
# ==========================================

def validar_hora_retiro(hora_retiro):

    ahora = timezone.localtime()

    apertura = time(8, 0)
    cierre = time(18, 0)

    if not apertura <= hora_retiro <= cierre:
        raise ValidationError({
            'hora_retiro': (
                'El horario de retiro debe estar '
                'entre las 08:00 y las 18:00.'
            )
        })

    fecha_retiro = timezone.make_aware(
        datetime.combine(
            ahora.date(),
            hora_retiro
        ),
        timezone.get_current_timezone()
    )

    minimo_retiro = ahora + timedelta(minutes=20)

    if fecha_retiro < minimo_retiro:
        raise ValidationError({
            'hora_retiro': (
                'Debes solicitar el pedido con al menos '
                '20 minutos de anticipación.'
            )
        })


# ==========================================
# CREAR PEDIDO
# ==========================================

@transaction.atomic
def crear_pedido(
    usuario,
    hora_retiro,
    productos,
    observacion=''
):

    validar_hora_retiro(hora_retiro)

    if not productos:
        raise ValidationError({
            'productos': 'El pedido no puede estar vacío.'
        })

    # Validar cantidades
    if any(item['cantidad'] < 1 for item in productos):
        raise ValidationError({
            'productos': 'Las cantidades deben ser positivas.'
        })

    total_unidades = sum(
        item['cantidad']
        for item in productos
    )

    if total_unidades > 10:
        raise ValidationError({
            'productos': (
                'El pedido no puede superar las 10 unidades.'
            )
        })

    # Obtener identificadores
    ids_productos = [
        item['producto']
        for item in productos
    ]

    # Evitar productos repetidos
    if len(ids_productos) != len(set(ids_productos)):
        raise ValidationError({
            'productos': (
                'No puedes repetir un producto. '
                'Modifica su cantidad.'
            )
        })

    # Bloquear productos durante la transacción
    productos_db = {
        producto.id: producto
        for producto in Producto.objects.select_for_update()
        .select_related('categoria')
        .filter(id__in=ids_productos)
        .order_by('id')
    }

    total = 0
    detalles = []

    # Validar cada producto
    for item in productos:

        producto = productos_db.get(item['producto'])
        cantidad = item['cantidad']

        if producto is None:
            raise ValidationError({
                'productos': (
                    f"El producto {item['producto']} no existe."
                )
            })

        if not producto.disponible:
            raise ValidationError({
                'productos': (
                    f'{producto.nombre} no está disponible.'
                )
            })

        if not producto.categoria.activa:
            raise ValidationError({
                'productos': (
                    f'La categoría de {producto.nombre} '
                    'no está activa.'
                )
            })

        if producto.stock < cantidad:
            raise ValidationError({
                'productos': (
                    f'Stock insuficiente para {producto.nombre}. '
                    f'Disponibles: {producto.stock}.'
                )
            })

        subtotal = producto.precio * cantidad

        total += subtotal

        detalles.append({
            'producto': producto,
            'cantidad': cantidad,
            'precio_unitario': producto.precio,
        })

    # Crear pedido
    pedido = Pedido.objects.create(
        usuario=usuario,
        hora_retiro=hora_retiro,
        observacion=observacion,
        estado=Pedido.Estado.PENDIENTE,
        total=total
    )

    # Registrar detalles y descontar stock
    for detalle in detalles:

        producto = detalle['producto']

        actualizado = Producto.objects.filter(
            pk=producto.pk,
            stock__gte=detalle['cantidad']
        ).update(
            stock=F('stock') - detalle['cantidad']
        )

        if actualizado != 1:
            raise ValidationError({
                'productos': (
                    f'El stock de {producto.nombre} ha cambiado.'
                )
            })

        DetallePedido.objects.create(
            pedido=pedido,
            producto=producto,
            cantidad=detalle['cantidad'],
            precio_unitario=detalle['precio_unitario']
        )

    return pedido

# ==========================================
# CANCELAR PEDIDO
# ==========================================

@transaction.atomic
def cancelar_pedido(pedido):

    actualizado = Pedido.objects.filter(
        pk=pedido.pk,
        estado=Pedido.Estado.PENDIENTE
    ).update(
        estado=Pedido.Estado.CANCELADO
    )

    if actualizado != 1:
        raise ValidationError({
            'detail': 'Solo puedes cancelar pedidos pendientes.'
        })

    for detalle in pedido.detalles.order_by('producto_id'):

        Producto.objects.filter(
            pk=detalle.producto_id
        ).update(
            stock=F('stock') + detalle.cantidad
        )

    pedido.refresh_from_db()

    return pedido

# ==========================================
# AVANZAR ESTADO DEL PEDIDO
# ==========================================

@transaction.atomic
def avanzar_estado_pedido(pedido):

    transiciones = {
        Pedido.Estado.PENDIENTE:
            Pedido.Estado.PREPARACION,

        Pedido.Estado.PREPARACION:
            Pedido.Estado.LISTO,

        Pedido.Estado.LISTO:
            Pedido.Estado.ENTREGADO,
    }

    siguiente_estado = transiciones.get(
        pedido.estado
    )

    if siguiente_estado is None:
        raise ValidationError({
            'detail': (
                'El pedido ya fue entregado o cancelado.'
            )
        })

    actualizado = Pedido.objects.filter(
        pk=pedido.pk,
        estado=pedido.estado
    ).update(
        estado=siguiente_estado
    )

    if actualizado != 1:
        raise ValidationError({
            'detail': (
                'El estado del pedido ha cambiado. '
                'Actualiza la página.'
            )
        })

    pedido.refresh_from_db()

    return pedido