from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from exercicios.models import Exercicio
from instrutor.models import Instrutor
from treinos.models import Treino, TreinoExercicio


class PermissoesETreinoTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username='usuario_teste', password='teste_seguro_123')
        self.client.force_login(self.usuario)

    def test_usuario_sem_permissao_recebe_403_com_mensagem(self):
        resposta = self.client.get(reverse('treinos:criar'))
        self.assertEqual(resposta.status_code, 403)
        self.assertContains(resposta, 'Você não possui permissão', status_code=403)

    def test_usuario_sem_permissao_nao_pode_criar_treino(self):
        resposta = self.client.post(reverse('treinos:criar'), data={'nome': 'Teste'})
        self.assertEqual(resposta.status_code, 403)

    def test_detalhes_treino_sem_exercicios(self):
        usuario_instrutor = get_user_model().objects.create_user(
            username='instrutor_teste', password='teste_seguro_123'
        )
        instrutor = Instrutor.objects.create(
            usuario=usuario_instrutor, nome='Instrutor Teste', cpf='00000000000',
            especialidade='Musculação', cref='TESTE123'
        )
        treino = Treino.objects.create(nome='Treino teste', objetivo='Condicionamento', instrutor=instrutor)
        resposta = self.client.get(reverse('treinos:detalhes', args=[treino.pk]))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Nenhum exercício associado')

    def test_detalhes_treino_com_exercicio_associado(self):
        usuario_instrutor = get_user_model().objects.create_user(
            username='instrutor_exercicio', password='teste_seguro_123'
        )
        instrutor = Instrutor.objects.create(
            usuario=usuario_instrutor, nome='Instrutor Exercicio',
            cpf='11111111111', especialidade='Musculação', cref='TESTE456'
        )
        treino = Treino.objects.create(nome='Treino A', objetivo='Força', instrutor=instrutor)
        exercicio = Exercicio.objects.create(nome='Agachamento', grupo_muscular='Pernas')
        TreinoExercicio.objects.create(treino=treino, exercicio=exercicio)
        resposta = self.client.get(reverse('treinos:detalhes', args=[treino.pk]))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Agachamento')


class VisibilidadeTreinosInstrutorTests(TestCase):
    def test_instrutor_ve_apenas_seus_treinos(self):
        usuario = User.objects.create_user(username='instrutor_login', password='teste_seguro_123')
        instrutor = Instrutor.objects.create(
            usuario=usuario, nome='Instrutor A', cpf='22222222222',
            especialidade='Musculação', cref='TESTE789'
        )
        outro = Instrutor.objects.create(
            nome='Instrutor B', cpf='33333333333',
            especialidade='Musculação', cref='TESTE790'
        )
        proprio = Treino.objects.create(nome='Treino próprio', objetivo='Força', instrutor=instrutor)
        alheio = Treino.objects.create(nome='Treino alheio', objetivo='Força', instrutor=outro)
        self.client.force_login(usuario)

        resposta = self.client.get(reverse('treinos:lista'))
        self.assertContains(resposta, proprio.nome)
        self.assertNotContains(resposta, alheio.nome)
        self.assertEqual(self.client.get(reverse('treinos:detalhes', args=[proprio.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('treinos:detalhes', args=[alheio.pk])).status_code, 404)
