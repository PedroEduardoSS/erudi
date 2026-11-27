from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrador'
        STUDENT = 'STUDENT', 'Estudante'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
        verbose_name='Perfil'
    )
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='Telefone')
    date_of_birth = models.DateField(blank=True, null=True, verbose_name='Data de Nascimento')

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN or self.is_superuser or self.is_staff

    @property
    def is_student_role(self):
        return self.role == self.Role.STUDENT

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
