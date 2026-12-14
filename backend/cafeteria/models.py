from django.db import models
from django.conf import settings
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
    RegexValidator,
)


# ==========================================
# MODELO CATEGORIA
# ==========================================

class Categoria(models.Model):

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'

    def __str__(self):
        return self.nombre


# ==========================================
# MODELO PRODUCTO
# ==========================================

class Producto(models.Model):

    codigo = models.CharField(
        max_length=7,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^CAF-[0-9]{3}\Z',
                message='El código debe tener formato CAF-000.'
            )
        ]
    )

    nombre = models.CharField(max_length=150)

    descripcion = models.TextField(blank=True)

    precio = models.PositiveIntegerField(
        validators=[
            MinValueValidator(
                100,
                message='El precio mínimo es $100.'
            ),
            MaxValueValidator(
                20000,
                message='El precio máximo es $20.000.'
            )
        ]
    )

    stock = models.PositiveIntegerField(
        default=0,
        validators=[
            MinValueValidator(
                0,
                message='El stock no puede ser negativo.'
            )
        ]
    )

    disponible = models.BooleanField(default=True)

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='productos'
    )

    class Meta:
        ordering = ['nombre', 'id']
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'

    def __str__(self):
        return f'{self.codigo} - {self.nombre}'


# ==========================================
# MODELO PEDIDO
# ==========================================

class Pedido(models.Model):

    class Estado(models.TextChoices):
        PENDIENTE = 'pendiente', 'Pendiente'
        PREPARACION = 'preparacion', 'En preparación'
        LISTO = 'listo', 'Listo'
        ENTREGADO = 'entregado', 'Entregado'
        CANCELADO = 'cancelado', 'Cancelado'

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pedidos'
    )

    fecha = models.DateTimeField(auto_now_add=True)

    hora_retiro = models.TimeField()

    observacion = models.TextField(
        blank=True,
        default=''
    )

    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE
    )

    total = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-fecha', '-id']
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'

    def __str__(self):
        return f'Pedido #{self.id} - {self.usuario.username}'


# ==========================================
# MODELO DETALLE PEDIDO
# ==========================================

class DetallePedido(models.Model):

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='detalles_pedido'
    )

    cantidad = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(10)
        ]
    )

    precio_unitario = models.PositiveIntegerField()

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    class Meta:
        verbose_name = 'Detalle de pedido'
        verbose_name_plural = 'Detalles de pedidos'

        constraints = [
            models.UniqueConstraint(
                fields=['pedido', 'producto'],
                name='producto_unico_por_pedido'
            )
        ]

    def __str__(self):
        return f'{self.producto.nombre} x {self.cantidad}'