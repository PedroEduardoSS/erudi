from django.db import models
from django.conf import settings


class PerfilFuncionario(models.Model):
    class Cargo(models.TextChoices):
        DIRETOR = 'DIRETOR', 'Diretor(a)'
        COORDENADOR = 'COORDENADOR', 'Coordenador(a) Pedagógico(a)'
        SECRETARIO = 'SECRETARIO', 'Secretário(a) Escolar'
        ASSISTENTE = 'ASSISTENTE', 'Assistente Administrativo'
        ORIENTADOR = 'ORIENTADOR', 'Orientador(a) Educacional'
        OUTRO = 'OUTRO', 'Outro Cargo Administrativo'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil_funcionario',
        verbose_name="Usuário"
    )
    cargo = models.CharField(
        max_length=50,
        choices=Cargo.choices,
        default=Cargo.ASSISTENTE,
        verbose_name="Cargo Institucional"
    )
    matricula_funcional = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="Matrícula Funcional"
    )
    departamento = models.CharField(
        max_length=100,
        blank=True,
        default="Secretaria Acadêmica",
        verbose_name="Departamento/Setor"
    )
    data_admissao = models.DateField(auto_now_add=True, verbose_name="Data de Admissão")

    class Meta:
        verbose_name = "Perfil de Funcionário"
        verbose_name_plural = "Perfis de Funcionários"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.get_cargo_display()}"


class Curso(models.Model):
    nome = models.CharField(max_length=150, unique=True, verbose_name="Nome do Curso")
    codigo = models.CharField(max_length=20, unique=True, verbose_name="Código do Curso")
    descricao = models.TextField(blank=True, verbose_name="Descrição")
    carga_horaria_total = models.PositiveIntegerField(verbose_name="Carga Horária Total (horas)")
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"
        ordering = ['nome']

    def __str__(self):
        return f"{self.codigo} - {self.nome}"


class Disciplina(models.Model):
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name='disciplinas', verbose_name="Curso")
    nome = models.CharField(max_length=150, verbose_name="Nome da Disciplina")
    codigo = models.CharField(max_length=20, unique=True, verbose_name="Código da Disciplina")
    ementa = models.TextField(blank=True, verbose_name="Ementa")
    carga_horaria = models.PositiveIntegerField(verbose_name="Carga Horária (horas)")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Disciplina"
        verbose_name_plural = "Disciplinas"
        ordering = ['nome']

    def __str__(self):
        return f"{self.codigo} - {self.nome} ({self.curso.codigo})"


class Turma(models.Model):
    class Turno(models.TextChoices):
        MANHA = 'MANHA', 'Manhã'
        TARDE = 'TARDE', 'Tarde'
        NOITE = 'NOITE', 'Noite'

    disciplina = models.ForeignKey(Disciplina, on_delete=models.CASCADE, related_name='turmas', verbose_name="Disciplina")
    codigo = models.CharField(max_length=30, unique=True, verbose_name="Código da Turma")
    ano = models.PositiveIntegerField(verbose_name="Ano Letivo")
    semestre = models.PositiveSmallIntegerField(choices=[(1, '1º Semestre'), (2, '2º Semestre')], verbose_name="Semestre")
    turno = models.CharField(max_length=10, choices=Turno.choices, default=Turno.MANHA, verbose_name="Turno")
    capacidade_maxima = models.PositiveIntegerField(default=40, verbose_name="Capacidade Máxima")
    ativo = models.BooleanField(default=True, verbose_name="Turma Ativa")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Turma"
        verbose_name_plural = "Turmas"
        ordering = ['-ano', '-semestre', 'codigo']
        unique_together = ('disciplina', 'ano', 'semestre', 'codigo')

    def __str__(self):
        return f"Turma {self.codigo} - {self.disciplina.nome} ({self.ano}/{self.semestre})"

    @property
    def total_matriculados(self):
        return self.matriculas.count()

    @property
    def vagas_restantes(self):
        return max(0, self.capacidade_maxima - self.total_matriculados)
