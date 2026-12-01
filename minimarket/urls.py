from django.urls import path
from . import views, api_views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('perfil/', views.perfil_view, name='perfil'),

    path('productos/', views.producto_lista, name='producto_lista'),
    path('productos/nuevo/', views.producto_crear, name='producto_crear'),
    path('productos/editar/<int:pk>/', views.producto_editar, name='producto_editar'),
    path('productos/eliminar/<int:pk>/', views.producto_eliminar, name='producto_eliminar'),
    path('categorias/', views.categoria_lista, name='categoria_lista'),
    path('proveedores/', views.proveedor_lista, name='proveedor_lista'),

    path('caja/', views.caja_pos, name='caja_pos'),
    path('ventas/', views.venta_lista, name='venta_lista'),
    path('ventas/<int:pk>/', views.boleta_detalle, name='boleta_detalle'),
    path('ventas/<int:pk>/estado/', views.venta_cambiar_estado, name='venta_cambiar_estado'),
    path('reportes/', views.reportes_ventas, name='reportes_ventas'),
    path('historial/', views.historial_lista, name='historial_lista'),

    path('api/productos/', api_views.ProductoListCreateAPIView.as_view(), name='api_productos'),
]
