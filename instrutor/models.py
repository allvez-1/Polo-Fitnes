from django.db import models
from django.conf import settings



class Instrutor(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='instrutor'
    )

    nome = models.CharField(max_length=150)
    cpf = models.CharField(
        max_length=14,
        unique=True
    )
    especialidade = models.CharField(
        max_length=100
    )
    cref = models.CharField(
        max_length=30,
        unique=True
    )
    ativo = models.BooleanField(
        default=True
    )
    def __str__(self):
        return self.nome
