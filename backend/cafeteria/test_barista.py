from datetime import time

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Categoria, Producto, Pedido


User = get_user_model()


# ==========================================
# PRUEBAS DEL ROL BARISTA
# ==========================================

class BaristaTest(APITestCase):

    def setUp(self):

        # Crear grupo barista
        self.grupo = Group.objects.create(
            name='barista'
        )

        # Crear usuario barista
        self.barista = User.objects.create_user(
            username='barista_test',
            password='PruebaTemporal123!',
            is_staff=False
        )

        self.barista.groups.add(self.grupo)

        # Crear cliente
        self.cliente = User.objects.create_user(
            username='cliente_test'
        )

        # Crear categoría
        self.categoria = Categoria.objects.create(
            nombre='Cafés'
        )

        # Crear producto
        self.producto = Producto.objects.create(
            codigo='CAF-001',
            nombre='Espresso',
            precio=1500,
            stock=20,
            disponible=True,
            categoria=self.categoria
        )

        # Crear pedido
        self.pedido = Pedido.objects.create(
            usuario=self.cliente,
            hora_retiro=time(12, 0),
            estado=Pedido.Estado.PENDIENTE,
            total=1500
        )

    # ======================================
    # TEST 1: RECONOCIMIENTO DEL ROL
    # ======================================

    def test_rol_barista(self):

        self.client.force_authenticate(
            user=self.barista
        )

        response = self.client.get('/api/me/')

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data['rol'],
            'barista'
        )

    # ======================================
    # TEST 2: GESTIÓN DE PEDIDOS
    # ======================================

    def test_gestion_pedidos_barista(self):

        self.client.force_authenticate(
            user=self.barista
        )

        response = self.client.get(
            '/api/pedidos/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data['count'],
            1
        )

        # Avanzar estados del pedido
        estados = [
            'preparacion',
            'listo',
            'entregado'
        ]

        for estado in estados:

            response = self.client.post(
                f'/api/pedidos/{self.pedido.id}/avanzar/'
            )

            self.assertEqual(
                response.status_code,
                status.HTTP_200_OK
            )

            self.pedido.refresh_from_db()

            self.assertEqual(
                self.pedido.estado,
                estado
            )

    # ======================================
    # TEST 3: RESTRICCIONES DEL CATÁLOGO
    # ======================================

    def test_restricciones_catalogo_barista(self):

        self.client.force_authenticate(
            user=self.barista
        )

        # Consultar productos
        response = self.client.get(
            '/api/productos/'
        )

        self.assertEqual(response.status_code, 200)

        # Crear producto
        response = self.client.post(
            '/api/productos/',
            {
                'codigo': 'CAF-002',
                'nombre': 'Latte',
                'precio': 2500,
                'stock': 10,
                'categoria': self.categoria.id
            },
            format='json'
        )

        self.assertEqual(response.status_code, 403)

        # Editar producto
        response = self.client.patch(
            f'/api/productos/{self.producto.id}/',
            {'precio': 3000},
            format='json'
        )

        self.assertEqual(response.status_code, 403)

        # Eliminar producto
        response = self.client.delete(
            f'/api/productos/{self.producto.id}/'
        )

        self.assertEqual(response.status_code, 403)

        # Crear categoría
        response = self.client.post(
            '/api/categorias/',
            {'nombre': 'Postres'},
            format='json'
        )

        self.assertEqual(response.status_code, 403)

        # Editar categoría
        response = self.client.patch(
            f'/api/categorias/{self.categoria.id}/',
            {'nombre': 'Nueva categoría'},
            format='json'
        )

        self.assertEqual(response.status_code, 403)

        # Eliminar categoría
        response = self.client.delete(
            f'/api/categorias/{self.categoria.id}/'
        )

        self.assertEqual(response.status_code, 403)