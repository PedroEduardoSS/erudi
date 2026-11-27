from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView, View
from django.urls import reverse_lazy

from accounts.decorators import admin_required
from accounts.models import User
from .models import Curso, Disciplina, Turma, PerfilFuncionario
from .forms import CursoForm, DisciplinaForm, TurmaForm, FuncionarioSignupForm, FuncionarioLoginForm


class FuncionarioSignupView(View):
    template_name = 'administracao/auth/signup.html'

    def get(self, request):
        if request.user.is_authenticated and request.user.is_admin_role:
            return redirect('administracao:dashboard')
        form = FuncionarioSignupForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = FuncionarioSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f"Cadastro administrativo realizado com sucesso! Bem-vindo(a), {user.first_name}.")
            return redirect('administracao:dashboard')
        return render(request, self.template_name, {'form': form})


class FuncionarioLoginView(View):
    template_name = 'administracao/auth/login.html'

    def get(self, request):
        if request.user.is_authenticated and request.user.is_admin_role:
            return redirect('administracao:dashboard')
        form = FuncionarioLoginForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = FuncionarioLoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f"Bem-vindo(a) de volta, {user.get_full_name() or user.username}!")
            return redirect('administracao:dashboard')
        return render(request, self.template_name, {'form': form})


@method_decorator(admin_required, name='dispatch')
class AdminDashboardView(TemplateView):
    template_name = 'administracao/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        perfil = getattr(user, 'perfil_funcionario', None)
        context['perfil_funcionario'] = perfil
        context['total_estudantes'] = User.objects.filter(role=User.Role.STUDENT).count()
        context['total_funcionarios'] = User.objects.filter(role=User.Role.ADMIN).count()
        context['total_cursos'] = Curso.objects.count()
        context['total_disciplinas'] = Disciplina.objects.count()
        context['total_turmas'] = Turma.objects.filter(ativo=True).count()
        context['cursos_recentes'] = Curso.objects.all()[:5]
        context['turmas_recentes'] = Turma.objects.select_related('disciplina', 'disciplina__curso').all()[:5]
        return context


# --- CURSOS ---
@method_decorator(admin_required, name='dispatch')
class CursoListView(ListView):
    model = Curso
    template_name = 'administracao/curso_list.html'
    context_object_name = 'cursos'
    paginate_by = 10


@method_decorator(admin_required, name='dispatch')
class CursoCreateView(CreateView):
    model = Curso
    form_class = CursoForm
    template_name = 'administracao/curso_form.html'
    success_url = reverse_lazy('administracao:curso_list')

    def form_valid(self, form):
        messages.success(self.request, "Curso cadastrado com sucesso!")
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class CursoUpdateView(UpdateView):
    model = Curso
    form_class = CursoForm
    template_name = 'administracao/curso_form.html'
    success_url = reverse_lazy('administracao:curso_list')

    def form_valid(self, form):
        messages.success(self.request, "Curso atualizado com sucesso!")
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class CursoDeleteView(DeleteView):
    model = Curso
    template_name = 'administracao/curso_confirm_delete.html'
    success_url = reverse_lazy('administracao:curso_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Curso removido com sucesso!")
        return super().delete(request, *args, **kwargs)


# --- DISCIPLINAS ---
@method_decorator(admin_required, name='dispatch')
class DisciplinaListView(ListView):
    model = Disciplina
    template_name = 'administracao/disciplina_list.html'
    context_object_name = 'disciplinas'
    paginate_by = 10

    def get_queryset(self):
        return Disciplina.objects.select_related('curso').all()


@method_decorator(admin_required, name='dispatch')
class DisciplinaCreateView(CreateView):
    model = Disciplina
    form_class = DisciplinaForm
    template_name = 'administracao/disciplina_form.html'
    success_url = reverse_lazy('administracao:disciplina_list')

    def form_valid(self, form):
        messages.success(self.request, "Disciplina cadastrada com sucesso!")
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class DisciplinaUpdateView(UpdateView):
    model = Disciplina
    form_class = DisciplinaForm
    template_name = 'administracao/disciplina_form.html'
    success_url = reverse_lazy('administracao:disciplina_list')

    def form_valid(self, form):
        messages.success(self.request, "Disciplina atualizada com sucesso!")
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class DisciplinaDeleteView(DeleteView):
    model = Disciplina
    template_name = 'administracao/disciplina_confirm_delete.html'
    success_url = reverse_lazy('administracao:disciplina_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Disciplina removida com sucesso!")
        return super().delete(request, *args, **kwargs)


# --- TURMAS ---
@method_decorator(admin_required, name='dispatch')
class TurmaListView(ListView):
    model = Turma
    template_name = 'administracao/turma_list.html'
    context_object_name = 'turmas'
    paginate_by = 10

    def get_queryset(self):
        return Turma.objects.select_related('disciplina', 'disciplina__curso').prefetch_related('matriculas').all()


@method_decorator(admin_required, name='dispatch')
class TurmaCreateView(CreateView):
    model = Turma
    form_class = TurmaForm
    template_name = 'administracao/turma_form.html'
    success_url = reverse_lazy('administracao:turma_list')

    def form_valid(self, form):
        messages.success(self.request, "Turma criada com sucesso!")
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class TurmaUpdateView(UpdateView):
    model = Turma
    form_class = TurmaForm
    template_name = 'administracao/turma_form.html'
    success_url = reverse_lazy('administracao:turma_list')

    def form_valid(self, form):
        messages.success(self.request, "Turma atualizada com sucesso!")
        return super().form_valid(form)


@method_decorator(admin_required, name='dispatch')
class TurmaDeleteView(DeleteView):
    model = Turma
    template_name = 'administracao/turma_confirm_delete.html'
    success_url = reverse_lazy('administracao:turma_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Turma removida com sucesso!")
        return super().delete(request, *args, **kwargs)
