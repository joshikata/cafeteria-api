from django.urls import path, include

from rest_framework.routers import SimpleRouter

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    ApiRootView,
    UsuarioActualView,
    CategoriaViewSet,
    ProductoViewSet,
)

from .views_pedidos import PedidoViewSet


# ==========================================
# ROUTER
# ==========================================

router = SimpleRouter()

router.register(
    'categorias',
    CategoriaViewSet,
    basename='categoria'
)

router.register(
    'productos',
    ProductoViewSet,
    basename='producto'
)

router.register(
    'pedidos',
    PedidoViewSet,
    basename='pedido'
)


# ==========================================
# ENDPOINTS
# ==========================================

urlpatterns = [

    path(
        '',
        ApiRootView.as_view(),
        name='api_root'
    ),

    path(
        'auth/login/',
        TokenObtainPairView.as_view(),
        name='login'
    ),

    path(
        'auth/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),

    path(
        'me/',
        UsuarioActualView.as_view(),
        name='usuario_actual'
    ),

    path('', include(router.urls)),
]