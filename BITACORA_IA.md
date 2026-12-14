# Bitácora de uso de IA · Cafetería Fiores

**Asignatura** — Programación Back End (TI3041)  
**Evaluación** — Sumativa 04 · API RESTful y cliente React  
**Fecha de registro** — 14 de diciembre de 2026  
**Herramienta** — ChatGPT con asistencia de programación

## Cómo utilicé la IA

Trabajé con la IA durante el desarrollo del backend, el frontend y el despliegue. Le entregué la pauta, fragmentos de código y resultados de las pruebas. Para revisar las sugerencias utilicé la terminal de VS Code, solicitudes HTTP desde PowerShell, pruebas automatizadas de Django y los registros de Render.

| Etapa | Qué solicité | Qué obtuve | Qué acepté o modifiqué |
|---|---|---|---|
| Configuración | Organizar Django y React en un repositorio | Estructura de carpetas, dependencias y configuración mediante variables de entorno | Mantuve SQLite para desarrollo y elegí PostgreSQL en Render para producción. Descarté usar Neon para reducir la cantidad de servicios |
| Autenticación | Iniciar sesión y reconocer el rol del usuario | Rutas de SimpleJWT, renovación y consulta de identidad | Comprobé que el login entregara ambos tokens. Cambié la forma de ingresar la contraseña en PowerShell para ocultarla al escribir |
| Catálogo | Crear operaciones de lectura y administración | Serializers, permisos, filtros y manejo de eliminaciones protegidas | Conservé las validaciones de precio, código y stock en el backend. Revisé el formato de los errores por campo |
| Pedidos | Aplicar las reglas de retiro, cantidades y stock | Servicio transaccional, historial por usuario y acciones para cancelar o avanzar | Mantuve la regla de anticipación cuando una prueba tardía fue rechazada. Esa respuesta solo demostró que funcionaba la validación horaria |
| React | Preparar una interfaz utilizable desde celular | Login, carta, carrito, historial y panel del encargado | Integré las pantallas en Vite y comprobé que la carta recuperara los productos desde Django |
| Cambio de rol | Incorporar un barista con acceso a pedidos y catálogo de solo lectura | Grupo de Django, permisos por operación y navegación por rol | Separé la gestión de pedidos de la edición del catálogo. Reservé la administración de productos para el encargado |
| Publicación | Conectar el frontend y la API en internet | Configuración de Render, Netlify y CORS | Elegí Netlify para React. Revisé los registros de Render y las respuestas HTTP de los servicios publicados |

## Errores y limitaciones de las propuestas de IA

### 1. El primer ejemplo de PowerShell dejaba visible la contraseña

**Propuesta recibida.** La IA sugirió pedir la contraseña con `Read-Host` sin ocultar la entrada. Además, el texto entre comillas se podía confundir con el valor que había que ingresar.

**Cómo lo detecté.** Al ejecutar el bloque, PowerShell mostró el texto y quedó esperando otra entrada. Al revisar la captura identifiqué que había escrito la clave en el mensaje de la consola.

**Corrección.** Utilicé `Read-Host -AsSecureString` con una indicación fija e ingresé la contraseña cuando la terminal la solicitó. Para verificar el resultado consulté únicamente los nombres de las propiedades de la respuesta.

**Resultado.** Aparecieron `access` y `refresh`. La comprobación se pudo hacer sin imprimir los tokens.

### 2. La integración de React omitía una dependencia de Vite

**Propuesta recibida.** La guía inicial indicaba conservar la configuración local de Vite e instalar React Router y Lucide. No contemplaba que el archivo de configuración importaba un complemento que faltaba en la instalación.

**Cómo lo detecté.** Al ejecutar `npm run dev`, Vite se detuvo con `ERR_MODULE_NOT_FOUND` para `@vitejs/plugin-react`.

**Corrección.** Instalé la dependencia de desarrollo con `npm install -D @vitejs/plugin-react@5` y reinicié Vite.

**Resultado.** El servidor inició, pude ingresar a la aplicación y visualicé las tarjetas del catálogo. Aprendí a revisar las importaciones de la configuración junto con las dependencias del proyecto.

### 3. El diagnóstico inicial del fallo en Render fue prematuro

**Propuesta recibida.** Al ver que la compilación terminaba bien y el proceso salía con código 1, la IA atribuyó el fallo a la falta de contraseñas de prueba antes de revisar la excepción final.

**Cómo lo detecté.** El registro completo mostraba `OperationalError: failed to resolve host`. Django intentaba resolver el nombre interno de PostgreSQL. El proceso todavía no había llegado a crear los usuarios.

**Corrección.** Revisé la dirección de conexión configurada en `DATABASE_URL` y la conexión con PostgreSQL. Después de ajustar la configuración, el registro mostró la carga de categorías, productos y usuarios, seguida del inicio de Gunicorn.

**Resultado.** Render informó que el despliegue estaba activo. En un despliegue posterior sí apareció una variable ausente, `DEMO_BARISTA_PASSWORD`. La agregué por separado. Los dos errores requerían acciones distintas.

### 4. Las pruebas propuestas para el barista omitían la carga inicial

**Propuesta recibida.** Las tres pruebas manuales creaban el usuario y asignaban el grupo directamente en `setUp()`. La IA dio por resuelta la creación de la cuenta al ver cuatro usuarios.

**Cómo lo detecté.** En la revisión de la versión `3c32c41`, las 26 pruebas pasaron, pero al ejecutar `cargar_datos` sobre una base nueva la función de roles devolvió `cliente` para la cuenta `barista`. El número de cuentas no demostraba que el grupo estuviera asignado.

**Corrección probada.** En una copia local se agregó la asignación del grupo al comando de carga. Se incorporó una prueba que ejecuta la carga dos veces, inicia sesión con JWT y consulta `/api/me/`. También se probó proteger el índice `/api/`, que en la revisión estaba configurado con `AllowAny`.

**Resultado.** La copia con las dos verificaciones adicionales superó 28 pruebas. Este resultado corresponde a la copia de trabajo. La publicación de esos ajustes y su comprobación en Render quedan pendientes.

## Evidencia y alcance

| Comprobación | Resultado observado |
|---|---|
| Pruebas específicas del rol barista | 3 pruebas aprobadas tras corregir el reconocimiento del grupo y los permisos |
| Revisión del repositorio en una base temporal | 26 pruebas aprobadas en el commit [3c32c41](https://github.com/joshikata/cafeteria-api/commit/3c32c4152aa363f967f729e6a1a23950a95a0b29) |
| Solicitud pública a `GET /api/me/` sin token | HTTP 401 con respuesta JSON |
| Solicitudes previas CORS para login y pedidos | HTTP 200 con autorización para el origen de Netlify |
| Recarga de `/pedidos` en Netlify | HTTP 200 con el documento de entrada de React |

Las comprobaciones públicas confirman que los servicios responden y que el navegador tiene permiso para comunicarse con la API. Falta verificar el recorrido completo con cuentas reales de prueba en producción, desde la creación del pedido hasta la entrega por el barista.

## Registro de autoría y aprendizaje

Recibí apoyo de IA en las funcionalidades descritas, aunque varios mensajes de commit iniciales omitieron la etiqueta correspondiente. Conservé el historial original para mantener la secuencia de trabajo.

La comprobación más útil fue repetir la instalación desde una base vacía. Las pruebas de permisos mostraban qué podía hacer un usuario que ya pertenecía al grupo. Probar el comando de carga y el login permitió revisar también cómo llegaba ese usuario a tener el rol correcto.
