from rest_framework import generics
from .models import Producto, HistorialOperacion
from .serializers import ProductoSerializer


class ProductoListCreateAPIView(generics.ListCreateAPIView):
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer

    def perform_create(self, serializer):
        producto = serializer.save()
        usuario = self.request.user if self.request.user.is_authenticated else None
        HistorialOperacion.objects.create(
            usuario=usuario,
            accion='CREAR',
            entidad='Producto (API)',
            detalle=f"Creado vía API: {producto.nombre} ({producto.codigo_barras})"
        )
