from django.contrib import admin
from .models import Curso, Disciplina, Turma, PerfilFuncionario

@admin.register(PerfilFuncionario)
class PerfilFuncionarioAdmin(admin.ModelAdmin):
    list_display = ('user', 'cargo', 'matricula_funcional', 'departamento', 'data_admissao')
    search_fields = ('matricula_funcional', 'user__username', 'user__first_name', 'user__last_name')
    list_filter = ('cargo', 'departamento')

@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'carga_horaria_total', 'ativo')
    search_fields = ('codigo', 'nome')
    list_filter = ('ativo',)

@admin.register(Disciplina)
class DisciplinaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'curso', 'carga_horaria')
    search_fields = ('codigo', 'nome')
    list_filter = ('curso',)

@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'disciplina', 'ano', 'semestre', 'turno', 'capacidade_maxima', 'ativo')
    search_fields = ('codigo', 'disciplina__nome')
    list_filter = ('ano', 'semestre', 'turno', 'ativo')
