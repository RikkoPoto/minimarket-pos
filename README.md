# Sistema de Inventario y Punto de Venta (Minimarket POS)

Aplicación web desarrollada en **Django** para la Evaluación Sumativa N°4 de Programación Back-End (INACAP).

## Instalación y ejecución local

1. Crear y activar entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Aplicar migraciones y cargar datos de prueba:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python cargar_datos.py
   ```
4. Iniciar servidor:
   ```bash
   python manage.py runserver
   ```

## Usuarios de Prueba (3 Roles)

| Rol | Usuario | Contraseña | Permisos |
| :--- | :--- | :--- | :--- |
| Administrador | `admin` | `Admin1234!` | Acceso total, eliminación de productos, anulación de ventas y auditoría. |
| Bodeguero | `bodega` | `Bodega1234!` | CRUD de productos, categorías, proveedores y consulta de historial. |
| Cajero | `cajero` | `Cajero1234!` | Operación de Caja POS, emisión de boletas con QR y consulta de inventario. |

## API RESTful (Django REST Framework)

- **Endpoint:** `GET /api/productos/` y `POST /api/productos/`
- **Ejemplo de cuerpo JSON para `POST`:**
```json
{
    "codigo_barras": "7809999000111",
    "nombre": "Bebida Energetica 500ml",
    "categoria": 1,
    "proveedor": 1,
    "precio_compra": 900,
    "precio_venta": 1500,
    "stock_actual": 20,
    "stock_minimo": 5,
    "activo": true
}
```

## URL del Sistema Desplegado
- Completar con la URL pública de Render / PythonAnywhere al subir el repositorio.

## Declaración de Uso de Inteligencia Artificial
Se utilizaron herramientas de inteligencia artificial como apoyo de la estructura del software y aplicar css y bootstrap para mejorar visualmente las paginas
