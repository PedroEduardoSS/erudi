from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.views.generic import RedirectView


@login_required
def dashboard_redirect(request):
    """
    Redireciona o usuário para o dashboard apropriado com base no perfil.
    """
    user = request.user
    if user.is_admin_role:
        return redirect('administracao:dashboard')
    elif user.is_student_role:
        return redirect('estudantes:dashboard')
    return redirect('account_login')
