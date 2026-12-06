from django.conf import settings
from django.db import models


class SolicitacaoAcesso(models.Model):
    class Perfil(models.TextChoices):
        ALUNO = 'aluno', 'Aluno'
        INSTRUTOR = 'instrutor', 'Instrutor'

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='solicitacao_acesso',
    )
    perfil = models.CharField(max_length=10, choices=Perfil.choices)
    aprovada = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.usuario} — {self.get_perfil_display()}'
