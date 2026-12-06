from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from planos.models import Plano
from .models import Aluno


class AcessoDoAlunoTests(TestCase):
    def test_aluno_ve_somente_seus_detalhes(self):
        plano = Plano.objects.create(nome='Mensal', valor=100, duracao_dias=30)
        usuario = get_user_model().objects.create_user('aluno_teste', password='SenhaForte123!')
        proprio = Aluno.objects.create(nome='Meu cadastro', cpf='11111111111', plano=plano, usuario=usuario)
        outro = Aluno.objects.create(nome='Outro aluno', cpf='22222222222', plano=plano)
        self.client.force_login(usuario)

        self.assertRedirects(self.client.get(reverse('alunos:lista')), reverse('alunos:detalhes', args=[proprio.pk]))
        self.assertEqual(self.client.get(reverse('alunos:detalhes', args=[proprio.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('alunos:detalhes', args=[outro.pk])).status_code, 404)
