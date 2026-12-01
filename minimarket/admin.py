from django.contrib import admin
from .models import (
    PerfilUsuario, Categoria, Proveedor,
    Producto, Venta, DetalleVenta, HistorialOperacion
)

admin.site.register(PerfilUsuario)
admin.site.register(Categoria)
admin.site.register(Proveedor)
admin.site.register(Producto)
admin.site.register(Venta)
admin.site.register(DetalleVenta)
admin.site.register(HistorialOperacion)
