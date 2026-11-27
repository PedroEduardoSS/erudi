import uuid
from django.db import models
from django.conf import settings
from administracao.models import Curso, Turma


def gerar_matricula():
    return str(uuid.uuid4().hex[:8].upper())


class PerfilEstudante(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil_estudante',
        verbose_name="Usuário"
    )
    matricula = models.CharField(
        max_length=20,
        unique=True,
        default=gerar_matricula,
        verbose_name="Número de Matrícula"
    )
    curso = models.ForeignKey(
        Curso,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='estudantes',
        verbose_name="Curso"
    )
    data_ingresso = models.DateField(auto_now_add=True, verbose_name="Data de Ingresso")
    endereco = models.CharField(max_length=255, blank=True, verbose_name="Endereço")

    class Meta:
        verbose_name = "Perfil de Estudante"
        verbose_name_plural = "Perfis de Estudantes"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.matricula})"


class MatriculaTurma(models.Model):
    class Situacao(models.TextChoices):
        CURSANDO = 'CURSANDO', 'Cursando'
        APROVADO = 'APROVADO', 'Aprovado'
        REPROVADO = 'REPROVADO', 'Reprovado por Nota'
        REPROVADO_FALTA = 'REPROVADO_FALTA', 'Reprovado por Falta'
        TRANCADO = 'TRANCADO', 'Trancado'

    estudante = models.ForeignKey(
        PerfilEstudante,
        on_delete=models.CASCADE,
        related_name='matriculas',
        verbose_name="Estudante"
    )
    turma = models.ForeignKey(
        Turma,
        on_delete=models.CASCADE,
        related_name='matriculas',
        verbose_name="Turma"
    )
    nota_1 = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, verbose_name="Nota 1")
    nota_2 = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, verbose_name="Nota 2")
    nota_final = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, verbose_name="Nota Final")
    frequencia = models.DecimalField(max_digits=5, decimal_places=2, default=100.0, verbose_name="Frequência (%)")
    situacao = models.CharField(
        max_length=20,
        choices=Situacao.choices,
        default=Situacao.CURSANDO,
        verbose_name="Situação"
    )
    data_matricula = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Matrícula em Turma"
        verbose_name_plural = "Matrículas em Turmas"
        unique_together = ('estudante', 'turma')
        ordering = ['-turma__ano', '-turma__semestre']

    def __str__(self):
        return f"{self.estudante.matricula} - {self.turma.codigo}"

    def calcular_media(self):
        if self.nota_1 is not None and self.nota_2 is not None:
            media = (self.nota_1 + self.nota_2) / 2
            self.nota_final = round(media, 2)
            if self.frequencia < 75:
                self.situacao = self.Situacao.REPROVADO_FALTA
            elif media >= 7.0:
                self.situacao = self.Situacao.APROVADO
            else:
                self.situacao = self.Situacao.REPROVADO
        return self.nota_final
