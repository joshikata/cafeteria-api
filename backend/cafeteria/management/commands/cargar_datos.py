
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction
from decouple import config

from cafeteria.models import Categoria, Producto


User = get_user_model()


class Command(BaseCommand):

    help = 'Carga los datos de prueba de Cafetería Fiores'

    @transaction.atomic
    def handle(self, *args, **options):

        self.stdout.write('Iniciando carga de datos...')

        # ======================================
        # CATEGORÍAS
        # ======================================

        categorias = [
            'Cafés',
            'Bebidas frías',
            'Pastelería',
            'Sándwiches',
        ]

        categorias_db = {}

        for nombre in categorias:

            categoria, creado = Categoria.objects.get_or_create(
                nombre=nombre,
                defaults={'activa': True}
            )

            categorias_db[nombre] = categoria

        self.stdout.write(
            self.style.SUCCESS('4 categorías procesadas.')
        )

        # ======================================
        # PRODUCTOS
        # ======================================

        productos = [
            # CAFÉS
            ('CAF-001', 'Espresso', 1500, 30, True, 'Cafés'),
            ('CAF-002', 'Americano', 1800, 25, True, 'Cafés'),
            ('CAF-003', 'Cappuccino', 2500, 20, True, 'Cafés'),
            ('CAF-004', 'Latte', 2700, 15, True, 'Cafés'),
            ('CAF-005', 'Mocaccino', 2900, 0, True, 'Cafés'),

            # BEBIDAS FRÍAS
            ('CAF-006', 'Iced Latte', 3200, 20, True, 'Bebidas frías'),
            ('CAF-007', 'Frappuccino', 3500, 15, True, 'Bebidas frías'),
            ('CAF-008', 'Limonada', 2000, 25, True, 'Bebidas frías'),
            ('CAF-009', 'Jugo Natural', 2200, 18, True, 'Bebidas frías'),
            ('CAF-010', 'Matcha Latte', 3800, 10, False, 'Bebidas frías'),

            # PASTELERÍA
            ('CAF-011', 'Brownie', 1500, 20, True, 'Pastelería'),
            ('CAF-012', 'Cheesecake', 3200, 12, True, 'Pastelería'),
            ('CAF-013', 'Muffin Chocolate', 1800, 15, True, 'Pastelería'),
            ('CAF-014', 'Croissant', 1900, 0, True, 'Pastelería'),
            ('CAF-015', 'Pie de Limón', 2800, 10, True, 'Pastelería'),

            # SÁNDWICHES
            ('CAF-016', 'Ave Palta', 3500, 15, True, 'Sándwiches'),
            ('CAF-017', 'Jamón Queso', 2800, 20, True, 'Sándwiches'),
            ('CAF-018', 'Barros Luco', 4200, 12, True, 'Sándwiches'),
            ('CAF-019', 'Vegetariano', 3900, 8, True, 'Sándwiches'),
            ('CAF-020', 'Italiano', 4500, 10, False, 'Sándwiches'),
        ]

        productos_creados = 0

        for codigo, nombre, precio, stock, disponible, categoria in productos:

            producto, creado = Producto.objects.get_or_create(
                codigo=codigo,
                defaults={
                    'nombre': nombre,
                    'descripcion': f'{nombre} de Cafetería Fiores',
                    'precio': precio,
                    'stock': stock,
                    'disponible': disponible,
                    'categoria': categorias_db[categoria],
                }
            )

            if creado:
                productos_creados += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'{productos_creados} productos creados.'
            )
        )

        # ======================================
        # USUARIOS DE PRUEBA
        # ======================================

        usuarios = [
            {
                'username': 'encargado',
                'email': 'encargado@example.com',
                'password': config('DEMO_ENCARGADO_PASSWORD'),
                'is_staff': True,
            },
            {
                'username': 'cliente1',
                'email': 'cliente1@example.com',
                'password': config('DEMO_CLIENTE1_PASSWORD'),
                'is_staff': False,
            },
            {
                'username': 'cliente2',
                'email': 'cliente2@example.com',
                'password': config('DEMO_CLIENTE2_PASSWORD'),
                'is_staff': False,
            },
            {
                'username': 'barista',
                'email': 'barista@example.com',
                'password': config('DEMO_BARISTA_PASSWORD'),
                'is_staff': False,
            }
        ]

        for datos in usuarios:

            if not datos['password'].strip():
                raise CommandError(
                    f"Falta la contraseña de {datos['username']}."
                )

            usuario, creado = User.objects.get_or_create(
                username=datos['username'],
                defaults={
                    'email': datos['email'],
                    'is_staff': datos['is_staff'],
                    'is_superuser': False,
                }
            )

            if creado:
                usuario.set_password(datos['password'])
                usuario.save()

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Usuario {usuario.username} creado.'
                    )
                )

            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'Usuario {usuario.username} ya existe.'
                    )
                )

        # ======================================
        # RESUMEN
        # ======================================

        self.stdout.write('')
        self.stdout.write('================================')
        self.stdout.write('       CAFETERÍA FIORES')
        self.stdout.write('================================')

        self.stdout.write(
            f'Categorías: {Categoria.objects.count()}'
        )

        self.stdout.write(
            f'Productos: {Producto.objects.count()}'
        )

        self.stdout.write(
            f'Productos agotados: '
            f'{Producto.objects.filter(stock=0).count()}'
        )

        self.stdout.write(
            f'Productos no disponibles: '
            f'{Producto.objects.filter(disponible=False).count()}'
        )

        self.stdout.write(
            f'Usuarios: {User.objects.count()}'
        )

        self.stdout.write('================================')

        self.stdout.write(
            self.style.SUCCESS(
                'Carga de datos finalizada correctamente.'
            )
        )