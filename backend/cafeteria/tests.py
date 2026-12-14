from datetime import time

from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from .models import (
    Categoria,
    Producto,
    Pedido,
    DetallePedido,
)


User = get_user_model()


# ==========================================
# PRUEBAS AUTOMATIZADAS DEL CATÁLOGO
# ==========================================

class CatalogoAPITest(APITestCase):

    def setUp(self):

        # Usuarios de prueba
        self.encargado = User.objects.create_user(
            username='encargado_test',
            is_staff=True
        )

        self.cliente = User.objects.create_user(
            username='cliente_test',
            is_staff=False
        )

        # Categorías de prueba
        self.categoria = Categoria.objects.create(
            nombre='Cafés'
        )

        self.categoria2 = Categoria.objects.create(
            nombre='Pastelería'
        )

        # Productos de prueba
        self.producto = Producto.objects.create(
            codigo='CAF-001',
            nombre='Espresso',
            descripcion='Café espresso',
            precio=1500,
            stock=20,
            disponible=True,
            categoria=self.categoria
        )

        self.producto2 = Producto.objects.create(
            codigo='CAF-002',
            nombre='Brownie',
            descripcion='Brownie de chocolate',
            precio=2000,
            stock=10,
            disponible=False,
            categoria=self.categoria2
        )

        # Datos válidos para crear productos
        self.datos_validos = {
            'codigo': 'CAF-003',
            'nombre': 'Cappuccino',
            'descripcion': 'Café con leche',
            'precio': 2500,
            'stock': 15,
            'disponible': True,
            'categoria': self.categoria.id,
        }

        self.url_productos = '/api/productos/'
        self.url_categorias = '/api/categorias/'

        self.url_producto = (
            f'/api/productos/{self.producto.id}/'
        )

    # ======================================
    # 01. ACCESO SIN AUTENTICACIÓN
    # ======================================

    def test_acceso_sin_autenticacion(self):

        response = self.client.get(
            self.url_productos
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # ======================================
    # 02. LISTAR PRODUCTOS
    # ======================================

    def test_listar_productos(self):

        self.client.force_authenticate(
            user=self.cliente
        )

        response = self.client.get(
            self.url_productos
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data['count'], 2)

    # ======================================
    # 03. CREAR PRODUCTO COMO ENCARGADO
    # ======================================

    def test_crear_producto_encargado(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        response = self.client.post(
            self.url_productos,
            self.datos_validos,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Producto.objects.filter(
                codigo='CAF-003'
            ).exists()
        )

    # ======================================
    # 04. CREAR PRODUCTO COMO CLIENTE
    # ======================================

    def test_cliente_no_puede_crear_producto(self):

        self.client.force_authenticate(
            user=self.cliente
        )

        response = self.client.post(
            self.url_productos,
            self.datos_validos,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertEqual(
            Producto.objects.count(),
            2
        )

    # ======================================
    # 05. CÓDIGO INVÁLIDO
    # ======================================

    def test_codigo_invalido(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        datos = self.datos_validos.copy()
        datos['codigo'] = 'ABC-123'

        response = self.client.post(
            self.url_productos,
            datos,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('codigo', response.data)

    # ======================================
    # 06. PRECIO INFERIOR AL MÍNIMO
    # ======================================

    def test_precio_inferior_minimo(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        datos = self.datos_validos.copy()
        datos['precio'] = 99

        response = self.client.post(
            self.url_productos,
            datos,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('precio', response.data)

    # ======================================
    # 07. PRECIO SUPERIOR AL MÁXIMO
    # ======================================

    def test_precio_superior_maximo(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        datos = self.datos_validos.copy()
        datos['precio'] = 20001

        response = self.client.post(
            self.url_productos,
            datos,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('precio', response.data)

    # ======================================
    # 08. STOCK NEGATIVO
    # ======================================

    def test_stock_negativo(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        datos = self.datos_validos.copy()
        datos['stock'] = -5

        response = self.client.post(
            self.url_productos,
            datos,
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn('stock', response.data)

    # ======================================
    # 09. BUSCAR POR NOMBRE
    # ======================================

    def test_buscar_por_nombre(self):

        self.client.force_authenticate(
            user=self.cliente
        )

        response = self.client.get(
            self.url_productos,
            {'search': 'Espresso'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)

        self.assertEqual(
            response.data['results'][0]['nombre'],
            'Espresso'
        )

    # ======================================
    # 10. BUSCAR POR CÓDIGO
    # ======================================

    def test_buscar_por_codigo(self):

        self.client.force_authenticate(
            user=self.cliente
        )

        response = self.client.get(
            self.url_productos,
            {'search': 'CAF-002'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)

        self.assertEqual(
            response.data['results'][0]['codigo'],
            'CAF-002'
        )

    # ======================================
    # 11. FILTRAR POR CATEGORÍA
    # ======================================

    def test_filtrar_categoria(self):

        self.client.force_authenticate(
            user=self.cliente
        )

        response = self.client.get(
            self.url_productos,
            {'categoria': self.categoria.id}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)

        self.assertEqual(
            response.data['results'][0]['categoria'],
            self.categoria.id
        )

    # ======================================
    # 12. FILTRAR POR DISPONIBILIDAD
    # ======================================

    def test_filtrar_disponibilidad(self):

        self.client.force_authenticate(
            user=self.cliente
        )

        response = self.client.get(
            self.url_productos,
            {'disponible': 'false'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)

        self.assertFalse(
            response.data['results'][0]['disponible']
        )

    # ======================================
    # 13. ELIMINAR CATEGORÍA CON PRODUCTOS
    # ======================================

    def test_eliminar_categoria_con_productos(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        response = self.client.delete(
            f'/api/categorias/{self.categoria.id}/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertTrue(
            Categoria.objects.filter(
                pk=self.categoria.id
            ).exists()
        )

    # ======================================
    # 14. EDITAR PRODUCTO
    # ======================================

    def test_editar_producto(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        response = self.client.patch(
            self.url_producto,
            {'precio': 3000},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.producto.refresh_from_db()

        self.assertEqual(
            self.producto.precio,
            3000
        )

    # ======================================
    # 15. ELIMINAR PRODUCTO
    # ======================================

    def test_eliminar_producto(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        response = self.client.delete(
            self.url_producto
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Producto.objects.filter(
                pk=self.producto.id
            ).exists()
        )

    # ======================================
    # 16. PRODUCTO INEXISTENTE
    # ======================================

    def test_producto_inexistente(self):

        self.client.force_authenticate(
            user=self.cliente
        )

        response = self.client.get(
            '/api/productos/999999/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # ======================================
    # 17. PAGINACIÓN
    # ======================================

    def test_paginacion_productos(self):

        self.client.force_authenticate(
            user=self.cliente
        )

        for i in range(3, 14):

            Producto.objects.create(
                codigo=f'CAF-{i:03d}',
                nombre=f'Producto {i}',
                precio=1500,
                stock=10,
                disponible=True,
                categoria=self.categoria
            )

        response = self.client.get(
            self.url_productos
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['count'],
            13
        )

        self.assertEqual(
            len(response.data['results']),
            10
        )

        self.assertIsNotNone(
            response.data['next']
        )

    # ======================================
    # 18. PRODUCTO ASOCIADO A UN PEDIDO
    # ======================================

    def test_eliminar_producto_con_pedido(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        pedido = Pedido.objects.create(
            usuario=self.cliente,
            hora_retiro=time(12, 0),
            total=1500
        )

        DetallePedido.objects.create(
            pedido=pedido,
            producto=self.producto,
            cantidad=1,
            precio_unitario=1500
        )

        response = self.client.delete(
            self.url_producto
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertTrue(
            Producto.objects.filter(
                pk=self.producto.id
            ).exists()
        )

# ==========================================
# PRUEBAS DE PRIVACIDAD DE PEDIDOS
# ==========================================

class PrivacidadPedidoTest(APITestCase):

    def setUp(self):

        self.cliente1 = User.objects.create_user(
            username='cliente_privado_1'
        )

        self.cliente2 = User.objects.create_user(
            username='cliente_privado_2'
        )

        self.encargado = User.objects.create_user(
            username='encargado_privado',
            is_staff=True
        )

        self.pedido1 = Pedido.objects.create(
            usuario=self.cliente1,
            hora_retiro=time(12, 0),
            total=4500
        )

        self.pedido2 = Pedido.objects.create(
            usuario=self.cliente2,
            hora_retiro=time(13, 0),
            total=6000
        )

    # Cliente consulta sus propios pedidos
    def test_historial_propio(self):

        self.client.force_authenticate(
            user=self.cliente1
        )

        response = self.client.get('/api/pedidos/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)

        self.assertEqual(
            response.data['results'][0]['id'],
            self.pedido1.id
        )

    # Cliente consulta pedido ajeno
    def test_pedido_ajeno_devuelve_404(self):

        self.client.force_authenticate(
            user=self.cliente1
        )

        response = self.client.get(
            f'/api/pedidos/{self.pedido2.id}/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # Cliente consulta su propio pedido
    def test_consultar_pedido_propio(self):

        self.client.force_authenticate(
            user=self.cliente1
        )

        response = self.client.get(
            f'/api/pedidos/{self.pedido1.id}/'
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data['id'],
            self.pedido1.id
        )

    # Encargado consulta pedidos del día
    def test_encargado_consulta_pedidos(self):

        self.client.force_authenticate(
            user=self.encargado
        )

        response = self.client.get('/api/pedidos/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 2)

    # Usuario sin autenticación
    def test_historial_sin_autenticacion(self):

        response = self.client.get('/api/pedidos/')

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )