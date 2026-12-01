# Sistema de Inventario y Punto de Venta (Minimarket POS)

Aplicación web desarrollada en **Django** para la Evaluación Sumativa N°4 de Programación Back-End (INACAP).

## Criterios y Formato de Entrega

- **Código fuente completo:** Proyecto Django organizado en `config/` y `minimarket/`, junto con sus plantillas en `templates/` y archivos estáticos.
- **Base de datos y datos de prueba:** Tablas generadas mediante migraciones de Django y pobladas con `cargar_datos.py` (usuarios, categorías, proveedores, productos, ventas e historial) para demostrar las funcionalidades en la presentación.
- **Dependencias:** Archivo `requirements.txt` con las librerías utilizadas del proyecto.
- **Documentación (`README.md`):** Instrucciones de instalación y ejecución local, usuarios de prueba por rol, endpoints de la API RESTful, URL del hosting y declaración de uso de IA.
- **Defensa y demostración:** Sistema operativo con información precargada para recorrer en vivo sus módulos y reglas de negocio.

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
- **Descripción:** Permite consultar el catálogo de productos en formato JSON (`GET`) y registrar nuevos productos validados en la misma base de datos (`POST`).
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
- [URL Publica del Deploy realizado en Render.](https://minimarket-pos-1t95.onrender.com/login/?next=/)

## Declaración de Uso de Inteligencia Artificial
Se utilizaron herramientas de inteligencia artificial como apoyo de la estructura del software y aplicar css y bootstrap para mejorar visualmente las paginas.
