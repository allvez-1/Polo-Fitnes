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
    nome = models.CharField(max_length=150, blank=True)
    cpf = models.CharField(max_length=14, blank=True)
    plano = models.ForeignKey(
        'planos.Plano',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='solicitacoes_acesso',
    )
    especialidade = models.CharField(max_length=100, blank=True)
    cref = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f'{self.usuario} — {self.get_perfil_display()}'
