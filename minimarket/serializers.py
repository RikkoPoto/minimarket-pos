from rest_framework import serializers
from .models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    proveedor_nombre = serializers.CharField(source='proveedor.razon_social', read_only=True)

    class Meta:
        model = Producto
        fields = [
            'id', 'codigo_barras', 'nombre', 'categoria', 'categoria_nombre',
            'proveedor', 'proveedor_nombre', 'precio_compra', 'precio_venta',
            'stock_actual', 'stock_minimo', 'activo'
        ]

    def validate(self, data):
        if data['precio_venta'] <= data['precio_compra']:
            raise serializers.ValidationError('El precio de venta debe ser superior al precio de compra.')
        return data
