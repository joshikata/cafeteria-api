# Cafetería Fiores ☕

Aplicación web para pedir productos de cafetería y coordinar su retiro en el campus. El cliente elige productos, confirma una hora de retiro y consulta el estado de su pedido. El barista y el encargado trabajan con los pedidos del día.

**Programación Back End · TI3041 · Evaluación Sumativa 04**

| Recurso | Enlace |
|---|---|
| Aplicación React en Netlify | [Abrir Cafetería Fiores](https://cafeteria-api.netlify.app) |
| API Django en Render | [Consultar la API](https://cafeteria-api-bylj.onrender.com/api/) |
| Repositorio | [joshikata/cafeteria-api](https://github.com/joshikata/cafeteria-api) |
| Registro de uso de IA | [BITACORA_IA.md](BITACORA_IA.md) |

## Usuarios de prueba

| Usuario | Rol previsto | Acciones | Variable de contraseña |
|---|---|---|---|
| `cliente1` | Cliente | Consultar la carta, comprar y cancelar pedidos propios pendientes | `DEMO_CLIENTE1_PASSWORD` |
| `cliente2` | Cliente | Realizar pedidos y comprobar la privacidad entre cuentas | `DEMO_CLIENTE2_PASSWORD` |
| `barista` | Barista | Consultar pedidos del día y avanzar su estado | `DEMO_BARISTA_PASSWORD` |
| `encargado` | Encargado | Gestionar pedidos, productos y categorías | `DEMO_ENCARGADO_PASSWORD` |

Las contraseñas de producción se comunican al evaluador por un canal privado. Para trabajar localmente, se definen en `backend/.env` antes de cargar los datos. El comando conserva las contraseñas de cuentas existentes. Para cambiar una clave local se puede ejecutar `python manage.py changepassword cliente1` desde `backend`.

## Arquitectura

- **Backend** · Django REST Framework, SimpleJWT y django-filter. Django valida los permisos, calcula los precios y actualiza el inventario.
- **Frontend** · React, React Router, Vite y Lucide React. La interfaz adapta las rutas y el menú al rol devuelto por la API.
- **Datos** · SQLite para desarrollo local y PostgreSQL en Render para producción. Cada pedido se relaciona con un usuario y contiene detalles que conservan el precio unitario al confirmar la compra.

## Instalación local

Se recomienda Python 3.13, Node.js 22.12 o posterior de la rama 22, npm y Git. Los comandos están escritos para PowerShell en Windows.

### 1. Descargar el proyecto y preparar Django

```powershell
git clone https://github.com/joshikata/cafeteria-api.git
cd cafeteria-api
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copia la clave generada en `SECRET_KEY`. Completa el archivo `backend/.env` con las siguientes variables. Agrega las que falten en la plantilla. Evita subir el archivo a Git.

| Variable | Configuración local |
|---|---|
| `SECRET_KEY` | Clave aleatoria generada para esta instalación |
| `DEBUG` | `True` en desarrollo y `False` en producción |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` |
| `DATABASE_URL` | `sqlite:///db.sqlite3` |
| `DEMO_ENCARGADO_PASSWORD` | Contraseña local del encargado |
| `DEMO_CLIENTE1_PASSWORD` | Contraseña local del primer cliente |
| `DEMO_CLIENTE2_PASSWORD` | Contraseña local del segundo cliente |
| `DEMO_BARISTA_PASSWORD` | Contraseña local del barista |

### 2. Crear las tablas y cargar los datos

```powershell
python manage.py check
python manage.py migrate
python manage.py cargar_datos
```

En una base vacía se crean cuatro categorías, veinte productos y cuatro cuentas. Dos productos tienen stock cero y dos están marcados como no disponibles.

**Comprobación del barista.** En la revisión del commit `3c32c41`, la carga inicial creó la cuenta sin asignarle el grupo. En una instalación local de esa versión, ejecuta este comando tras comprobar que se trata de la cuenta de demostración recién creada. Se puede repetir sin duplicar el grupo.

```powershell
python manage.py shell -c "from django.contrib.auth.models import Group, User; u=User.objects.get(username='barista', email='barista@example.com', is_staff=False, is_superuser=False); g,_=Group.objects.get_or_create(name='barista'); u.groups.add(g)"
```

Para comprobar los roles e iniciar la API, usa la misma terminal.

```powershell
python manage.py shell -c "from django.contrib.auth.models import User; from cafeteria.roles import rol_usuario; print([(u.username, rol_usuario(u)) for u in User.objects.all()])"
python manage.py runserver
```

### 3. Iniciar React

Abre una segunda terminal en la raíz del repositorio.

```powershell
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

Abre [localhost:5173](http://localhost:5173). La aplicación utiliza por defecto `http://127.0.0.1:8000/api`. Para elegir otro servidor, define `VITE_API_URL` en `frontend/.env` y reinicia Vite. Esta variable es pública y solo debe contener la URL de la API.

## Referencia de la API

Todas las rutas de la tabla incluyen el prefijo `/api/`. Los cuerpos de las solicitudes y respuestas utilizan JSON. El inicio de sesión recibe `username` y `password` y devuelve `access` y `refresh`. El token de acceso dura 30 minutos y el de refresco, un día. Las solicitudes protegidas incluyen la cabecera `Authorization: Bearer <access>`.

| Método | Ruta | Acceso y función |
|---|---|---|
| GET | `/api/` | Índice de rutas. Público en la versión revisada |
| POST | `/api/auth/login/` | Iniciar sesión |
| POST | `/api/auth/refresh/` | Obtener otro token de acceso enviando un refresh válido |
| GET | `/api/me/` | Consultar identidad y rol de la sesión |
| GET | `/api/categorias/` | Listar categorías con sesión |
| POST | `/api/categorias/` | Crear categoría como encargado |
| GET | `/api/categorias/{id}/` | Consultar una categoría con sesión |
| PUT, PATCH, DELETE | `/api/categorias/{id}/` | Reemplazar, editar o eliminar como encargado |
| GET | `/api/productos/` | Listar, buscar y filtrar con sesión |
| POST | `/api/productos/` | Crear producto como encargado |
| GET | `/api/productos/{id}/` | Consultar producto con sesión |
| PUT, PATCH, DELETE | `/api/productos/{id}/` | Reemplazar, editar o eliminar como encargado |
| GET | `/api/pedidos/` | Historial propio del cliente o pedidos del día para el personal |
| POST | `/api/pedidos/` | Crear un pedido como cliente |
| GET | `/api/pedidos/{id}/` | Consultar un pedido permitido para el usuario |
| POST | `/api/pedidos/{id}/cancelar/` | El cliente cancela un pedido propio pendiente |
| POST | `/api/pedidos/{id}/avanzar/` | Barista o encargado avanza un estado |

Los listados devuelven hasta 10 elementos por página. La respuesta incluye `count`, `next`, `previous` y `results`.

| Consulta | Ejemplo |
|---|---|
| Buscar por nombre o código | `/api/productos/?search=Latte` |
| Filtrar por categoría y disponibilidad | `/api/productos/?categoria=1&disponible=true` |
| Consultar la segunda página | `/api/productos/?page=2` |
| Filtrar pedidos del día | `/api/pedidos/?estado=pendiente` |

### Ejemplo de creación de pedido

Enviar a `POST /api/pedidos/`. Selecciona identificadores existentes y ajusta la hora al momento de la prueba.

```json
{
  "hora_retiro": "15:30",
  "observacion": "Café sin azúcar",
  "productos": [
    {"producto": 1, "cantidad": 2},
    {"producto": 11, "cantidad": 1}
  ]
}
```

El retiro se agenda para el mismo día entre las 08:00 y las 18:00 de Chile, con al menos 20 minutos de anticipación. El límite de 10 unidades se aplica al pedido completo. La API valida disponibilidad y stock, toma los precios vigentes y guarda el pedido y sus detalles en una transacción. Si falla una operación, se revierten los cambios.

El flujo es **Pendiente → En preparación → Listo → Entregado**. Solo la cancelación de un pedido pendiente repone el stock. El catálogo exige códigos como `CAF-001`, precios de $100 a $20.000 CLP y existencias no negativas.

| Código HTTP | Interpretación |
|---|---|
| 200, 201, 204 | Operación correcta, creación o eliminación sin contenido |
| 400 | Datos inválidos o regla de negocio incumplida |
| 401 | Credenciales ausentes, inválidas o vencidas |
| 403 | El rol carece de permiso para la operación |
| 404 | Recurso inexistente o pedido ajeno al cliente |
| 409 | Categoría con productos o producto vinculado a pedidos |

## Pruebas y despliegue

Desde `backend`, con el entorno virtual activo, ejecuta las pruebas de la aplicación o las específicas del barista.

```powershell
python manage.py test cafeteria -v 2
python manage.py test cafeteria.test_barista -v 2
```

Para comprobar la privacidad, crea un pedido con `cliente1` y consulta su identificador con el token de `cliente2`. Debe responder 404. Con el barista, comprueba que `/api/me/` indique `barista`, que pueda avanzar un pedido del día y que editar un producto devuelva 403.

| Servicio | Configuración |
|---|---|
| Render | Directorio `backend`. Instalar dependencias y ejecutar `python manage.py collectstatic --noinput` |
| Inicio de Django | `python manage.py migrate && python manage.py cargar_datos && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` |
| PostgreSQL | Configurar `DATABASE_URL` como secreto en Render y mantener `DEBUG=False` |
| Hosts y CORS | Autorizar el dominio de Render en `ALLOWED_HOSTS` y el origen HTTPS de Netlify en `CORS_ALLOWED_ORIGINS` |
| Netlify | Directorio `frontend`, comando `npm ci && npm run build`, salida `dist`. Definir `VITE_API_URL` con la URL pública del backend terminada en `/api` |

La regla de `frontend/public/_redirects` permite recargar las rutas internas de React. Si cambia la URL de la API, hay que volver a compilar el frontend.
