# Fiores · React

Para usar en el Vite que ya creaste, copia src, index.html, public y .env.example dentro de frontend. Conserva tu package.json, ESLint y la configuración de Vite. Instala con npm install react-router-dom@7 lucide-react. Si prefieres usar el proyecto independiente de este ZIP, incluye también package.json y package-lock.json y ejecuta npm ci con Node 22.12+.

Arranca Django en 127.0.0.1:8000 y Vite con npm run dev -- --port 5173 --strictPort. Entra en http://localhost:5173. El login utiliza los usuarios de Django. El carrito se mantiene mientras navegas y se vacía al recargar o salir. Los tokens están en sessionStorage.

Para publicar configura VITE_API_URL con la URL HTTPS de Django terminada en /api y habilita el origen exacto del frontend en Django. Compila con npm run build. Publica dist. public/_redirects permite recargar rutas en Netlify.

## Commits desde frontend en PowerShell
Revisa git status antes de empezar y usa estos comandos sin otros cambios preparados. Si git ya tiene registrado el proyecto inicial de Vite, solo se incluirán los cambios nuevos.

    git add index.html package*.json .env.example public/_redirects src/main.jsx src/api.js src/style.css
    git commit -m "[IA] Integrar sesión JWT y navegación protegida por rol"
    git add src/data.js src/pages/Carta.jsx
    git commit -m "[IA] Mostrar catálogo con búsqueda y filtros"
    git add src/pages/Carrito.jsx
    git commit -m "[IA] Confirmar pedidos desde el carrito"
    git add src/pages/Pedidos.jsx
    git commit -m "[IA] Gestionar pedidos según el rol y estado"
    git add src/pages/Productos.jsx
    git commit -m "[IA] Administrar productos con validaciones por campo"

## Pruebas con Django
1. Prueba una clave incorrecta, luego inicia sesión con cliente1. En /productos debe aparecer Acceso denegado.
2. Busca Latte y cambia de categoría. Comprueba que un producto agotado no permita agregarlo.
3. Antes de las 17:40 de Chile confirma un pedido con al menos 20 minutos de margen. Cancélalo desde Mis pedidos y verifica el stock.
4. Con encargado revisa los pedidos de hoy, filtra por estado y avanza un pedido. Intenta guardar un precio de 99 y revisa el error bajo el precio.
5. Cierra sesión y recarga /pedidos. Debe volver al login.
