from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def rol_requerido(*roles_permitidos):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            perfil = getattr(request.user, 'perfil', None)
            if perfil and perfil.rol in roles_permitidos:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'Acceso denegado: no tienes permisos para esta sección.')
            return redirect('dashboard')
        return _wrapped_view
    return decorator
