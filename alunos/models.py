from django.db import models
from django.conf import settings
from datetime import timedelta
from django.utils import timezone

from planos.models import Plano


class Aluno(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='aluno'
    )
    nome = models.CharField(max_length=150)
    cpf = models.CharField(max_length=14, unique=True)

    data_matricula = models.DateField(default=timezone.localdate)
    data_vencimento = models.DateField(blank=True, null=True)

    ativo = models.BooleanField(default=True)

    plano = models.ForeignKey(
        Plano,
        on_delete=models.PROTECT,
        related_name="alunos"
    )

    def __str__(self):
        return self.nome
