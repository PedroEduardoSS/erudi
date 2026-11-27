from functools import wraps
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required


def admin_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.is_admin_role:
            return view_func(request, *args, **kwargs)
        raise PermissionDenied("Acesso restrito a administradores.")
    return _wrapped_view


def student_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.is_student_role or request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        raise PermissionDenied("Acesso restrito a estudantes.")
    return _wrapped_view
