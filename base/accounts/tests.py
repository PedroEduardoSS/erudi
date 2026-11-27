from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import User
from administracao.models import Curso, Disciplina, Turma
from estudantes.models import PerfilEstudante, MatriculaTurma


class AcademicSystemTests(TestCase):
    def setUp(self):
        self.client = Client()

        # Admin user
        self.admin_user = User.objects.create_user(
            username='admin_test',
            email='admin@erudi.com',
            password='testpassword123',
            role=User.Role.ADMIN
        )

        # Student user
        self.student_user = User.objects.create_user(
            username='student_test',
            email='student@erudi.com',
            password='testpassword123',
            role=User.Role.STUDENT
        )

        # Dados escolares
        self.curso = Curso.objects.create(
            nome="Ciência da Computação",
            codigo="CC01",
            carga_horaria_total=3200
        )
        self.disciplina = Disciplina.objects.create(
            curso=self.curso,
            nome="Algoritmos I",
            codigo="ALG101",
            carga_horaria=60
        )
        self.turma = Turma.objects.create(
            disciplina=self.disciplina,
            codigo="TURMA-2026-1",
            ano=2026,
            semestre=1,
            capacidade_maxima=30
        )

    def test_dashboard_redirect_admin(self):
        self.client.login(username='admin_test', password='testpassword123')
        response = self.client.get(reverse('accounts:dashboard_redirect'))
        self.assertRedirects(response, reverse('administracao:dashboard'))

    def test_dashboard_redirect_student(self):
        self.client.login(username='student_test', password='testpassword123')
        response = self.client.get(reverse('accounts:dashboard_redirect'))
        self.assertRedirects(response, reverse('estudantes:dashboard'))

    def test_student_cannot_access_admin_portal(self):
        self.client.login(username='student_test', password='testpassword123')
        response = self.client.get(reverse('administracao:dashboard'))
        self.assertEqual(response.status_code, 403)

    def test_student_enrollment_in_turma(self):
        self.client.login(username='student_test', password='testpassword123')
        response = self.client.post(
            reverse('estudantes:matricular_turma', kwargs={'pk': self.turma.pk}),
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            MatriculaTurma.objects.filter(
                turma=self.turma,
                estudante__user=self.student_user
            ).exists()
        )

    def test_funcionario_signup_and_access(self):
        # Cadastro de funcionário
        signup_data = {
            'first_name': 'Carlos',
            'last_name': 'Coordenador',
            'username': 'carlos_coord',
            'email': 'carlos@erudi.com',
            'password': 'password123',
            'password_confirm': 'password123',
            'cargo': 'COORDENADOR',
            'matricula_funcional': 'FUNC-2026-99',
            'departamento': 'Coordenação Pedagógica'
        }
        response = self.client.post(reverse('administracao:signup'), data=signup_data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username='carlos_coord').exists())
        novo_user = User.objects.get(username='carlos_coord')
        self.assertTrue(novo_user.is_admin_role)
        self.assertEqual(novo_user.perfil_funcionario.cargo, 'COORDENADOR')

        # Acesso ao dashboard com sucesso
        dash_response = self.client.get(reverse('administracao:dashboard'))
        self.assertEqual(dash_response.status_code, 200)

    def test_grade_calculation(self):
        perfil, _ = PerfilEstudante.objects.get_or_create(user=self.student_user)
        matricula = MatriculaTurma.objects.create(
            estudante=perfil,
            turma=self.turma,
            nota_1=8.0,
            nota_2=7.0,
            frequencia=80.0
        )
        matricula.calcular_media()
        self.assertEqual(matricula.nota_final, 7.5)
        self.assertEqual(matricula.situacao, MatriculaTurma.Situacao.APROVADO)
