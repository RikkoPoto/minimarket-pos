import csv
import io
import base64
import json
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.utils import timezone
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

from .models import (
    PerfilUsuario, Categoria, Proveedor,
    Producto, Venta, DetalleVenta, HistorialOperacion
)
from .forms import ProductoForm, CategoriaForm, ProveedorForm, PerfilForm
from .permissions import rol_requerido


def registrar_historial(usuario, accion, entidad, detalle):
    HistorialOperacion.objects.create(
        usuario=usuario,
        accion=accion,
        entidad=entidad,
        detalle=detalle
    )


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenido, {user.first_name or user.username}.')
            return redirect('dashboard')
        messages.error(request, 'Usuario o contraseña incorrectos.')
    return render(request, 'login.html')


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'Has cerrado sesión correctamente.')
    return redirect('login')


@login_required
def dashboard(request):
    hoy = timezone.localdate()
    ventas_hoy = Venta.objects.filter(fecha_hora__date=hoy, estado='COMPLETADA')
    total_ventas_hoy = ventas_hoy.aggregate(Sum('total'))['total__sum'] or 0
    cantidad_boletas_hoy = ventas_hoy.count()
    total_productos = Producto.objects.filter(activo=True).count()
    productos_criticos = [p for p in Producto.objects.filter(activo=True) if p.stock_critico]

    labels = []
    datos_ventas = []
    for i in range(6, -1, -1):
        dia = hoy - timedelta(days=i)
        suma = Venta.objects.filter(fecha_hora__date=dia, estado='COMPLETADA').aggregate(Sum('total'))['total__sum'] or 0
        labels.append(dia.strftime('%d/%m'))
        datos_ventas.append(suma)

    ultimas_ventas = Venta.objects.all()[:6]
    ultimos_movimientos = HistorialOperacion.objects.all()[:6]

    context = {
        'total_ventas_hoy': total_ventas_hoy,
        'cantidad_boletas_hoy': cantidad_boletas_hoy,
        'total_productos': total_productos,
        'cantidad_criticos': len(productos_criticos),
        'productos_criticos': productos_criticos[:5],
        'labels_json': json.dumps(labels),
        'datos_ventas_json': json.dumps(datos_ventas),
        'ultimas_ventas': ultimas_ventas,
        'ultimos_movimientos': ultimos_movimientos,
    }
    return render(request, 'dashboard.html', context)


@login_required
def perfil_view(request):
    perfil, _ = PerfilUsuario.objects.get_or_create(
        user=request.user,
        defaults={'rol': 'ADMIN' if request.user.is_superuser else 'CAJERO', 'rut': f'00.000.00{request.user.id}-K'}
    )
    form_perfil = PerfilForm(instance=perfil)
    form_password = PasswordChangeForm(request.user)

    if request.method == 'POST':
        if 'guardar_perfil' in request.POST:
            form_perfil = PerfilForm(request.POST, instance=perfil)
            if form_perfil.is_valid():
                form_perfil.save()
                registrar_historial(request.user, 'EDITAR', 'PerfilUsuario', f'Actualizó perfil de {request.user.username}')
                messages.success(request, 'Datos personales actualizados.')
                return redirect('perfil')
        elif 'cambiar_password' in request.POST:
            form_password = PasswordChangeForm(request.user, request.POST)
            if form_password.is_valid():
                user = form_password.save()
                update_session_auth_hash(request, user)
                registrar_historial(request.user, 'EDITAR', 'Usuario', f'Cambio de contraseña para {request.user.username}')
                messages.success(request, 'Contraseña actualizada con éxito.')
                return redirect('perfil')

    return render(request, 'perfil.html', {
        'perfil': perfil,
        'form_perfil': form_perfil,
        'form_password': form_password,
    })


@login_required
def producto_lista(request):
    q = request.GET.get('q', '').strip()
    categoria_id = request.GET.get('categoria', '')
    estado_stock = request.GET.get('stock', '')

    productos = Producto.objects.select_related('categoria', 'proveedor').all()

    if q:
        productos = productos.filter(Q(nombre__icontains=q) | Q(codigo_barras__icontains=q))
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)
    if estado_stock == 'critico':
        productos = [p for p in productos if p.stock_critico]
    elif estado_stock == 'normal':
        productos = [p for p in productos if not p.stock_critico]

    paginator = Paginator(productos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categorias = Categoria.objects.all()
    return render(request, 'inventario/producto_lista.html', {
        'page_obj': page_obj,
        'categorias': categorias,
        'q': q,
        'categoria_id': categoria_id,
        'estado_stock': estado_stock,
    })


@login_required
@rol_requerido('ADMIN', 'BODEGUERO')
def producto_crear(request):
    form = ProductoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        producto = form.save()
        registrar_historial(request.user, 'CREAR', 'Producto', f'Creó producto {producto.nombre} ({producto.codigo_barras})')
        messages.success(request, 'Producto registrado correctamente.')
        return redirect('producto_lista')
    return render(request, 'inventario/producto_form.html', {'form': form, 'titulo': 'Nuevo Producto'})


@login_required
@rol_requerido('ADMIN', 'BODEGUERO')
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    form = ProductoForm(request.POST or None, instance=producto)
    if request.method == 'POST' and form.is_valid():
        producto = form.save()
        registrar_historial(request.user, 'EDITAR', 'Producto', f'Editó producto {producto.nombre} (Stock: {producto.stock_actual})')
        messages.success(request, 'Producto actualizado.')
        return redirect('producto_lista')
    return render(request, 'inventario/producto_form.html', {'form': form, 'titulo': 'Editar Producto'})


@login_required
@rol_requerido('ADMIN')
def producto_eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        nombre = producto.nombre
        try:
            producto.delete()
            registrar_historial(request.user, 'ELIMINAR', 'Producto', f'Eliminó producto {nombre}')
            messages.success(request, 'Producto eliminado.')
        except Exception:
            messages.error(request, 'No se puede eliminar un producto que ya tiene ventas asociadas.')
        return redirect('producto_lista')
    return render(request, 'inventario/confirmar_eliminar.html', {'objeto': producto, 'tipo': 'Producto'})


@login_required
@rol_requerido('ADMIN', 'BODEGUERO')
def categoria_lista(request):
    categorias = Categoria.objects.all()
    form = CategoriaForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        cat = form.save()
        registrar_historial(request.user, 'CREAR', 'Categoria', f'Creó categoría {cat.nombre}')
        messages.success(request, 'Categoría agregada.')
        return redirect('categoria_lista')
    return render(request, 'inventario/categoria_lista.html', {'categorias': categorias, 'form': form})


@login_required
@rol_requerido('ADMIN', 'BODEGUERO')
def proveedor_lista(request):
    proveedores = Proveedor.objects.all()
    form = ProveedorForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        prov = form.save()
        registrar_historial(request.user, 'CREAR', 'Proveedor', f'Creó proveedor {prov.razon_social}')
        messages.success(request, 'Proveedor registrado.')
        return redirect('proveedor_lista')
    return render(request, 'inventario/proveedor_lista.html', {'proveedores': proveedores, 'form': form})


@login_required
@rol_requerido('ADMIN', 'CAJERO')
def caja_pos(request):
    productos = Producto.objects.filter(activo=True, stock_actual__gt=0)
    carrito = request.session.get('carrito', {})

    if request.method == 'POST':
        accion = request.POST.get('accion')

        if accion == 'agregar':
            prod_id = str(request.POST.get('producto_id'))
            cantidad = int(request.POST.get('cantidad', 1))
            producto = get_object_or_404(Producto, pk=prod_id)
            actual_en_carro = carrito.get(prod_id, 0)
            if cantidad <= 0 or (actual_en_carro + cantidad) > producto.stock_actual:
                messages.error(request, f'Stock insuficiente para {producto.nombre}. Disponible: {producto.stock_actual}.')
            else:
                carrito[prod_id] = actual_en_carro + cantidad
                request.session['carrito'] = carrito
                messages.success(request, f'Agregado: {cantidad}x {producto.nombre}')
            return redirect('caja_pos')

        elif accion == 'quitar':
            prod_id = str(request.POST.get('producto_id'))
            if prod_id in carrito:
                del carrito[prod_id]
                request.session['carrito'] = carrito
            return redirect('caja_pos')

        elif accion == 'vaciar':
            request.session['carrito'] = {}
            return redirect('caja_pos')

        elif accion == 'procesar':
            if not carrito:
                messages.error(request, 'La caja está vacía. Agrega al menos un producto.')
                return redirect('caja_pos')

            metodo_pago = request.POST.get('metodo_pago', 'EFECTIVO')
            estado_venta = request.POST.get('estado_venta', 'COMPLETADA')

            try:
                with transaction.atomic():
                    ultimo_id = (Venta.objects.order_by('-id').first().id + 1) if Venta.objects.exists() else 1
                    numero_boleta = f"BOL-{ultimo_id:05d}"
                    venta = Venta.objects.create(
                        numero_boleta=numero_boleta,
                        cajero=request.user,
                        metodo_pago=metodo_pago,
                        estado=estado_venta,
                        total=0
                    )
                    total_venta = 0
                    for prod_id, cant in carrito.items():
                        prod = Producto.objects.select_for_update().get(pk=prod_id)
                        if cant > prod.stock_actual:
                            raise ValueError(f'Stock insuficiente para {prod.nombre}.')
                        subtotal = prod.precio_venta * cant
                        DetalleVenta.objects.create(
                            venta=venta,
                            producto=prod,
                            cantidad=cant,
                            precio_unitario=prod.precio_venta,
                            subtotal=subtotal
                        )
                        prod.stock_actual -= cant
                        prod.save()
                        total_venta += subtotal

                    venta.total = total_venta
                    venta.save()
                    request.session['carrito'] = {}
                    registrar_historial(
                        request.user, 'CREAR', 'Venta',
                        f'Emitió {venta.numero_boleta} por ${venta.total} ({venta.get_estado_display()})'
                    )
                    messages.success(request, f'Venta {venta.numero_boleta} registrada por ${venta.total}.')
                    return redirect('boleta_detalle', pk=venta.pk)
            except ValueError as e:
                messages.error(request, str(e))
                return redirect('caja_pos')

    items_carrito = []
    total_carrito = 0
    for prod_id, cant in carrito.items():
        prod = Producto.objects.filter(pk=prod_id).first()
        if prod:
            sub = prod.precio_venta * cant
            total_carrito += sub
            items_carrito.append({'producto': prod, 'cantidad': cant, 'subtotal': sub})

    return render(request, 'ventas/caja_pos.html', {
        'productos': productos,
        'items_carrito': items_carrito,
        'total_carrito': total_carrito,
    })


@login_required
def venta_lista(request):
    estado = request.GET.get('estado', '')
    metodo = request.GET.get('metodo', '')
    ventas = Venta.objects.select_related('cajero').all()
    if estado:
        ventas = ventas.filter(estado=estado)
    if metodo:
        ventas = ventas.filter(metodo_pago=metodo)

    paginator = Paginator(ventas, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'ventas/venta_lista.html', {
        'page_obj': page_obj,
        'estado': estado,
        'metodo': metodo,
    })


@login_required
def boleta_detalle(request, pk):
    venta = get_object_or_404(Venta.objects.select_related('cajero'), pk=pk)
    detalles = venta.detalles.select_related('producto').all()

    qr_texto = (
        f"MINIMARKET POS | {venta.numero_boleta} | "
        f"Fecha: {venta.fecha_hora:%d/%m/%Y %H:%M} | "
        f"Total: ${venta.total} | Estado: {venta.get_estado_display()}"
    )
    qr_img = qrcode.make(qr_texto)
    buffer = io.BytesIO()
    qr_img.save(buffer, format='PNG')
    qr_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

    return render(request, 'ventas/boleta_detalle.html', {
        'venta': venta,
        'detalles': detalles,
        'qr_base64': qr_base64,
    })


@login_required
@rol_requerido('ADMIN', 'CAJERO')
def venta_cambiar_estado(request, pk):
    venta = get_object_or_404(Venta, pk=pk)
    if request.method == 'POST':
        nuevo_estado = request.POST.get('nuevo_estado')
        if venta.estado == 'ANULADA':
            messages.error(request, 'Una venta anulada no puede volver a modificarse.')
            return redirect('venta_lista')

        if nuevo_estado in ['PENDIENTE', 'COMPLETADA', 'ANULADA'] and nuevo_estado != venta.estado:
            with transaction.atomic():
                if nuevo_estado == 'ANULADA':
                    perfil = getattr(request.user, 'perfil', None)
                    if not request.user.is_superuser and (not perfil or perfil.rol != 'ADMIN'):
                        messages.error(request, 'Solo el Administrador puede anular ventas.')
                        return redirect('venta_lista')
                    for det in venta.detalles.select_related('producto'):
                        det.producto.stock_actual += det.cantidad
                        det.producto.save()
                venta.estado = nuevo_estado
                venta.save()
                registrar_historial(
                    request.user, 'ESTADO', 'Venta',
                    f'{venta.numero_boleta} cambió a {venta.get_estado_display()}'
                )
                messages.success(request, f'Estado de {venta.numero_boleta} actualizado a {venta.get_estado_display()}.')
    return redirect('venta_lista')


@login_required
def reportes_ventas(request):
    fecha_inicio = request.GET.get('fecha_inicio', '')
    fecha_fin = request.GET.get('fecha_fin', '')
    metodo = request.GET.get('metodo', '')

    ventas = Venta.objects.filter(estado='COMPLETADA').select_related('cajero')
    if fecha_inicio:
        ventas = ventas.filter(fecha_hora__date__gte=fecha_inicio)
    if fecha_fin:
        ventas = ventas.filter(fecha_hora__date__lte=fecha_fin)
    if metodo:
        ventas = ventas.filter(metodo_pago=metodo)

    total_periodo = ventas.aggregate(Sum('total'))['total__sum'] or 0

    exportar = request.GET.get('exportar', '')
    if exportar == 'csv':
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="reporte_ventas_minimarket.csv"'
        writer = csv.writer(response, delimiter=';')
        writer.writerow(['N Boleta', 'Fecha y Hora', 'Cajero', 'Metodo Pago', 'Estado', 'Total CLP'])
        for v in ventas:
            writer.writerow([
                v.numero_boleta, v.fecha_hora.strftime('%d/%m/%Y %H:%M'),
                v.cajero.username, v.get_metodo_pago_display(), v.get_estado_display(), v.total
            ])
        return response

    elif exportar == 'pdf':
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="reporte_ventas_minimarket.pdf"'
        p = canvas.Canvas(response, pagesize=letter)
        y = 750
        p.setFont('Helvetica-Bold', 14)
        p.drawString(50, y, 'REPORTE DE VENTAS - MINIMARKET POS')
        y -= 25
        p.setFont('Helvetica', 10)
        p.drawString(50, y, f'Total recaudado en seleccion: ${total_periodo} CLP')
        y -= 30
        p.setFont('Helvetica-Bold', 10)
        p.drawString(50, y, 'Boleta | Fecha | Cajero | Metodo | Total')
        y -= 15
        p.setFont('Helvetica', 9)
        for v in ventas:
            if y < 60:
                p.showPage()
                y = 750
            linea = f"{v.numero_boleta} | {v.fecha_hora:%d/%m/%Y %H:%M} | {v.cajero.username} | {v.get_metodo_pago_display()} | ${v.total}"
            p.drawString(50, y, linea)
            y -= 15
        p.save()
        return response

    return render(request, 'ventas/reportes.html', {
        'ventas': ventas,
        'total_periodo': total_periodo,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
        'metodo': metodo,
    })


@login_required
@rol_requerido('ADMIN', 'BODEGUERO')
def historial_lista(request):
    registros = HistorialOperacion.objects.select_related('usuario').all()
    paginator = Paginator(registros, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'historial.html', {'page_obj': page_obj})
