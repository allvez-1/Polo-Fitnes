from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Instrutor


class AcessoDoInstrutorTests(TestCase):
    def test_instrutor_ve_somente_seus_detalhes(self):
        usuario = get_user_model().objects.create_user('instrutor_teste', password='SenhaForte123!')
        proprio = Instrutor.objects.create(
            nome='Meu cadastro', cpf='11111111111', especialidade='Musculação',
            cref='TESTE001', usuario=usuario,
        )
        outro = Instrutor.objects.create(
            nome='Outro instrutor', cpf='22222222222', especialidade='Musculação',
            cref='TESTE002',
        )
        self.client.force_login(usuario)

        self.assertRedirects(self.client.get(reverse('instrutor:lista')), reverse('instrutor:detalhes', args=[proprio.pk]))
        self.assertEqual(self.client.get(reverse('instrutor:detalhes', args=[proprio.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('instrutor:detalhes', args=[outro.pk])).status_code, 404)
