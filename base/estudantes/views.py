from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView, ListView, View
from django.core.exceptions import PermissionDenied

from accounts.decorators import student_required
from administracao.models import Turma
from .models import PerfilEstudante, MatriculaTurma
from .forms import PerfilEstudanteForm


def get_or_create_student_profile(user):
    profile, _ = PerfilEstudante.objects.get_or_create(user=user)
    return profile


@method_decorator(student_required, name='dispatch')
class StudentDashboardView(TemplateView):
    template_name = 'estudantes/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        perfil = get_or_create_student_profile(self.request.user)
        context['perfil'] = perfil
        context['matriculas_ativas'] = (
            MatriculaTurma.objects
            .filter(estudante=perfil, situacao=MatriculaTurma.Situacao.CURSANDO)
            .select_related('turma', 'turma__disciplina', 'turma__disciplina__curso')
        )
        context['total_disciplinas'] = context['matriculas_ativas'].count()
        return context


@method_decorator(student_required, name='dispatch')
class BoletimView(TemplateView):
    template_name = 'estudantes/boletim.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        perfil = get_or_create_student_profile(self.request.user)
        context['perfil'] = perfil
        context['historico_matriculas'] = (
            MatriculaTurma.objects
            .filter(estudante=perfil)
            .select_related('turma', 'turma__disciplina')
            .order_by('-turma__ano', '-turma__semestre')
        )
        return context


@method_decorator(student_required, name='dispatch')
class MinhasTurmasView(TemplateView):
    template_name = 'estudantes/minhas_turmas.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        perfil = get_or_create_student_profile(self.request.user)
        context['perfil'] = perfil
        context['turmas_inscritas'] = (
            MatriculaTurma.objects
            .filter(estudante=perfil)
            .select_related('turma', 'turma__disciplina')
        )
        # Turmas disponíveis para matrícula (que ele ainda não está matriculado)
        turmas_ja_matriculadas = context['turmas_inscritas'].values_list('turma_id', flat=True)
        context['turmas_disponiveis'] = (
            Turma.objects
            .filter(ativo=True)
            .exclude(id__in=turmas_ja_matriculadas)
            .select_related('disciplina', 'disciplina__curso')
        )
        return context


@method_decorator(student_required, name='dispatch')
class MatricularTurmaView(View):
    def post(self, request, pk):
        perfil = get_or_create_student_profile(request.user)
        turma = get_object_or_404(Turma, pk=pk, ativo=True)

        if turma.vagas_restantes <= 0:
            messages.error(request, "Não há vagas restantes para esta turma.")
            return redirect('estudantes:minhas_turmas')

        if MatriculaTurma.objects.filter(estudante=perfil, turma=turma).exists():
            messages.warning(request, "Você já está matriculado nesta turma.")
            return redirect('estudantes:minhas_turmas')

        MatriculaTurma.objects.create(estudante=perfil, turma=turma)
        messages.success(request, f"Matrícula realizada com sucesso na turma {turma.codigo}!")
        return redirect('estudantes:minhas_turmas')


@method_decorator(student_required, name='dispatch')
class PerfilEditView(View):
    template_name = 'estudantes/perfil.html'

    def get(self, request):
        perfil = get_or_create_student_profile(request.user)
        form = PerfilEstudanteForm(instance=perfil)
        return render(request, self.template_name, {'form': form, 'perfil': perfil})

    def post(self, request):
        perfil = get_or_create_student_profile(request.user)
        form = PerfilEstudanteForm(request.POST, instance=perfil)
        if form.is_valid():
            form.save()
            messages.success(request, "Seus dados foram atualizados com sucesso!")
            return redirect('estudantes:perfil')
        return render(request, self.template_name, {'form': form, 'perfil': perfil})
