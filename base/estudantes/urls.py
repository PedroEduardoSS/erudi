from django.urls import path
from . import views

app_name = 'estudantes'

urlpatterns = [
    path('', views.StudentDashboardView.as_view(), name='dashboard'),
    path('boletim/', views.BoletimView.as_view(), name='boletim'),
    path('turmas/', views.MinhasTurmasView.as_view(), name='minhas_turmas'),
    path('turmas/<int:pk>/matricular/', views.MatricularTurmaView.as_view(), name='matricular_turma'),
    path('perfil/', views.PerfilEditView.as_view(), name='perfil'),
]
