import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from minimarket.models import (
    PerfilUsuario, Categoria, Proveedor, Producto, Venta, DetalleVenta, HistorialOperacion
)


def poblar():
    usuarios_data = [
        ('admin', 'Admin1234!', 'ADMIN', 'Agustín', 'Gálvez', '11.111.111-1'),
        ('bodega', 'Bodega1234!', 'BODEGUERO', 'Carlos', 'Muñoz', '22.222.222-2'),
        ('cajero', 'Cajero1234!', 'CAJERO', 'Camila', 'Rojas', '33.333.333-3'),
    ]
    for username, pwd, rol, nombre, apellido, rut in usuarios_data:
        user, created = User.objects.get_or_create(username=username)
        if created:
            user.set_password(pwd)
            user.first_name = nombre
            user.last_name = apellido
            user.email = f"{username}@minimarket.cl"
            if rol == 'ADMIN':
                user.is_staff = True
                user.is_superuser = True
            user.save()
        PerfilUsuario.objects.get_or_create(
            user=user,
            defaults={'rol': rol, 'rut': rut, 'telefono': '+56912345678'}
        )

    cat_bebidas, _ = Categoria.objects.get_or_create(nombre='Bebidas y Jugos', descripcion='Bebidas gaseosas, aguas y néctares')
    cat_lacteos, _ = Categoria.objects.get_or_create(nombre='Lácteos y Huevos', descripcion='Leches, yogures, quesos y huevos')
    cat_abarrotes, _ = Categoria.objects.get_or_create(nombre='Abarrotes', descripcion='Arroz, fideos, aceite, conservas y harinas')
    cat_snacks, _ = Categoria.objects.get_or_create(nombre='Snacks y Panadería', descripcion='Galletas, papas fritas, pan y dulces')

    prov_ccu, _ = Proveedor.objects.get_or_create(
        rut_empresa='90.413.000-1',
        defaults={'razon_social': 'Distribuidora CCU Chile', 'telefono': '+56224273000', 'correo': 'ventas@ccu.cl'}
    )
    prov_soprole, _ = Proveedor.objects.get_or_create(
        rut_empresa='92.138.000-5',
        defaults={'razon_social': 'Soprole Comercial S.A.', 'telefono': '+56224208000', 'correo': 'pedidos@soprole.cl'}
    )
    prov_carozzi, _ = Proveedor.objects.get_or_create(
        rut_empresa='96.591.040-9',
        defaults={'razon_social': 'Empresas Carozzi S.A.', 'telefono': '+56223776000', 'correo': 'contacto@carozzi.cl'}
    )

    productos_iniciales = [
        ('7801610001112', 'Coca-Cola Original 1.5L', cat_bebidas, prov_ccu, 1100, 1790, 24, 6),
        ('7801610002225', 'Agua Mineral Cachantun Sin Gas 1.6L', cat_bebidas, prov_ccu, 650, 1100, 30, 8),
        ('7801620003338', 'Jugo Watts Naranja 1.5L', cat_bebidas, prov_ccu, 980, 1590, 4, 6),
        ('7802900004441', 'Leche Entera Soprole 1L', cat_lacteos, prov_soprole, 820, 1250, 18, 5),
        ('7802900005554', 'Yoghurt Batido Frutilla 125g', cat_lacteos, prov_soprole, 220, 390, 40, 10),
        ('7802900006667', 'Queso Gauda Laminado 250g', cat_lacteos, prov_soprole, 1850, 2790, 3, 5),
        ('7802575007770', 'Tallarines Carozzi N°5 400g', cat_abarrotes, prov_carozzi, 690, 1090, 25, 6),
        ('7802575008883', 'Arroz Grado 1 Miraflores 1kg', cat_abarrotes, prov_carozzi, 950, 1490, 20, 5),
        ('7802575009996', 'Salsa de Tomate Pomarola 200g', cat_abarrotes, prov_carozzi, 420, 690, 35, 8),
        ('7802575010107', 'Galletas Triton Chocolate 126g', cat_snacks, prov_carozzi, 580, 950, 2, 5),
        ('7801610011210', 'Papas Fritas Lays Corte Americano 140g', cat_snacks, prov_ccu, 1150, 1850, 15, 4),
        ('7802575012323', 'Atún Lomitos en Agua 170g', cat_abarrotes, prov_carozzi, 1050, 1650, 16, 5),
    ]

    for cod, nom, cat, prov, pc, pv, stock, smin in productos_iniciales:
        Producto.objects.get_or_create(
            codigo_barras=cod,
            defaults={
                'nombre': nom,
                'categoria': cat,
                'proveedor': prov,
                'precio_compra': pc,
                'precio_venta': pv,
                'stock_actual': stock,
                'stock_minimo': smin,
            }
        )

    cajero = User.objects.get(username='cajero')
    if not Venta.objects.exists():
        p1 = Producto.objects.get(codigo_barras='7801610001112')
        p2 = Producto.objects.get(codigo_barras='7802575007770')
        v1 = Venta.objects.create(
            numero_boleta='BOL-00001',
            cajero=cajero,
            metodo_pago='EFECTIVO',
            estado='COMPLETADA',
            total=(p1.precio_venta * 2) + p2.precio_venta
        )
        DetalleVenta.objects.create(venta=v1, producto=p1, cantidad=2, precio_unitario=p1.precio_venta, subtotal=p1.precio_venta * 2)
        DetalleVenta.objects.create(venta=v1, producto=p2, cantidad=1, precio_unitario=p2.precio_venta, subtotal=p2.precio_venta)
        HistorialOperacion.objects.create(
            usuario=cajero,
            accion='CREAR',
            entidad='Venta',
            detalle='Carga inicial: Emitió BOL-00001'
        )

    print("Datos de prueba cargados correctamente.")


if __name__ == '__main__':
    poblar()
