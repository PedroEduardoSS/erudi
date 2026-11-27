from django.urls import path
from . import views

app_name = 'administracao'

urlpatterns = [
    # Auth específica de funcionários/administração
    path('login/', views.FuncionarioLoginView.as_view(), name='login'),
    path('cadastro/', views.FuncionarioSignupView.as_view(), name='signup'),

    # Dashboard
    path('', views.AdminDashboardView.as_view(), name='dashboard'),
    
    # Cursos
    path('cursos/', views.CursoListView.as_view(), name='curso_list'),
    path('cursos/novo/', views.CursoCreateView.as_view(), name='curso_create'),
    path('cursos/<int:pk>/editar/', views.CursoUpdateView.as_view(), name='curso_update'),
    path('cursos/<int:pk>/remover/', views.CursoDeleteView.as_view(), name='curso_delete'),

    # Disciplinas
    path('disciplinas/', views.DisciplinaListView.as_view(), name='disciplina_list'),
    path('disciplinas/nova/', views.DisciplinaCreateView.as_view(), name='disciplina_create'),
    path('disciplinas/<int:pk>/editar/', views.DisciplinaUpdateView.as_view(), name='disciplina_update'),
    path('disciplinas/<int:pk>/remover/', views.DisciplinaDeleteView.as_view(), name='disciplina_delete'),

    # Turmas
    path('turmas/', views.TurmaListView.as_view(), name='turma_list'),
    path('turmas/nova/', views.TurmaCreateView.as_view(), name='turma_create'),
    path('turmas/<int:pk>/editar/', views.TurmaUpdateView.as_view(), name='turma_update'),
    path('turmas/<int:pk>/remover/', views.TurmaDeleteView.as_view(), name='turma_delete'),
]
