from django.db import models
from django.contrib.auth.models import User


class PerfilUsuario(models.Model):
    ROLES = [
        ('ADMIN', 'Administrador'),
        ('BODEGUERO', 'Bodeguero'),
        ('CAJERO', 'Cajero'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    rol = models.CharField(max_length=20, choices=ROLES, default='CAJERO')
    rut = models.CharField(max_length=12, unique=True)
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_rol_display()}"


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Proveedor(models.Model):
    rut_empresa = models.CharField(max_length=15, unique=True)
    razon_social = models.CharField(max_length=120)
    telefono = models.CharField(max_length=20)
    correo = models.EmailField()

    class Meta:
        ordering = ['razon_social']

    def __str__(self):
        return self.razon_social


class Producto(models.Model):
    codigo_barras = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=120)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='productos')
    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, related_name='productos')
    precio_compra = models.PositiveIntegerField()
    precio_venta = models.PositiveIntegerField()
    stock_actual = models.PositiveIntegerField(default=0)
    stock_minimo = models.PositiveIntegerField(default=5)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['nombre']

    @property
    def stock_critico(self):
        return self.stock_actual <= self.stock_minimo

    def __str__(self):
        return f"[{self.codigo_barras}] {self.nombre}"


class Venta(models.Model):
    METODOS_PAGO = [
        ('EFECTIVO', 'Efectivo'),
        ('DEBITO', 'Tarjeta Débito/Crédito'),
        ('TRANSFERENCIA', 'Transferencia'),
    ]
    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('COMPLETADA', 'Completada'),
        ('ANULADA', 'Anulada'),
    ]
    numero_boleta = models.CharField(max_length=20, unique=True)
    cajero = models.ForeignKey(User, on_delete=models.PROTECT, related_name='ventas')
    fecha_hora = models.DateTimeField(auto_now_add=True)
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO, default='EFECTIVO')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='COMPLETADA')
    total = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"Boleta {self.numero_boleta} (${self.total})"


class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.PositiveIntegerField()
    subtotal = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.cantidad}x {self.producto.nombre}"


class HistorialOperacion(models.Model):
    ACCIONES = [
        ('CREAR', 'Creación'),
        ('EDITAR', 'Modificación'),
        ('ESTADO', 'Cambio de Estado'),
        ('ELIMINAR', 'Eliminación'),
    ]
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    accion = models.CharField(max_length=20, choices=ACCIONES)
    entidad = models.CharField(max_length=50)
    detalle = models.TextField()
    fecha_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"{self.fecha_hora:%d/%m/%Y %H:%M} - {self.usuario} - {self.accion}"
