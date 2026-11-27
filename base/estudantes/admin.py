from django.contrib import admin
from .models import PerfilEstudante, MatriculaTurma


@admin.register(PerfilEstudante)
class PerfilEstudanteAdmin(admin.ModelAdmin):
    list_display = ('matricula', 'user', 'curso', 'data_ingresso')
    search_fields = ('matricula', 'user__username', 'user__first_name', 'user__last_name')
    list_filter = ('curso', 'data_ingresso')


@admin.register(MatriculaTurma)
class MatriculaTurmaAdmin(admin.ModelAdmin):
    list_display = ('estudante', 'turma', 'nota_1', 'nota_2', 'nota_final', 'frequencia', 'situacao')
    list_filter = ('situacao', 'turma__ano', 'turma__semestre')
    search_fields = ('estudante__matricula', 'estudante__user__username', 'turma__codigo')
